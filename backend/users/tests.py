from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import User


class UserModelTest(TestCase):
    """Tests para el modelo User"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            team_preference='Atlético Nacional'
        )
    
    def test_user_creation(self):
        """Test de creación de usuario"""
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.team_preference, 'Atlético Nacional')
        self.assertFalse(self.user.is_premium)
    
    def test_user_str(self):
        """Test de representación string del usuario"""
        self.assertEqual(str(self.user), 'testuser (test@example.com)')
    
    def test_get_full_name(self):
        """Test de obtención de nombre completo"""
        self.user.first_name = 'Test'
        self.user.last_name = 'User'
        self.user.save()
        self.assertEqual(self.user.get_full_name(), 'Test User')


class RegisterViewTest(APITestCase):
    """Tests para la vista de registro"""
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('register')
        self.valid_payload = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'SecurePass123!',
            'password2': 'SecurePass123!',
            'team_preference': 'Millonarios'
        }
    
    def test_register_user_success(self):
        """Test de registro exitoso"""
        response = self.client.post(
            self.register_url,
            self.valid_payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('tokens', response.data)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['username'], 'newuser')
    
    def test_register_user_password_mismatch(self):
        """Test de registro con contraseñas que no coinciden"""
        invalid_payload = self.valid_payload.copy()
        invalid_payload['password2'] = 'DifferentPass123!'
        
        response = self.client.post(
            self.register_url,
            invalid_payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_register_user_short_username(self):
        """Test de registro con username muy corto"""
        invalid_payload = self.valid_payload.copy()
        invalid_payload['username'] = 'ab'
        
        response = self.client.post(
            self.register_url,
            invalid_payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_register_user_duplicate_email(self):
        """Test de registro con email duplicado"""
        User.objects.create_user(
            username='existinguser',
            email='newuser@example.com',
            password='pass123'
        )
        
        response = self.client.post(
            self.register_url,
            self.valid_payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginViewTest(APITestCase):
    """Tests para la vista de login"""
    
    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse('login')
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='TestPass123!'
        )
    
    def test_login_success_with_username(self):
        """Test de login exitoso con username"""
        payload = {
            'username': 'testuser',
            'password': 'TestPass123!'
        }
        response = self.client.post(self.login_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('tokens', response.data)
        self.assertIn('access', response.data['tokens'])
    
    def test_login_success_with_email(self):
        """Test de login exitoso con email"""
        payload = {
            'username': 'test@example.com',
            'password': 'TestPass123!'
        }
        response = self.client.post(self.login_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_login_invalid_credentials(self):
        """Test de login con credenciales inválidas"""
        payload = {
            'username': 'testuser',
            'password': 'WrongPassword'
        }
        response = self.client.post(self.login_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserProfileViewTest(APITestCase):
    """Tests para la vista de perfil de usuario"""
    
    def setUp(self):
        self.client = APIClient()
        self.profile_url = reverse('user-profile')
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='TestPass123!',
            first_name='Test',
            last_name='User'
        )
        self.client.force_authenticate(user=self.user)
    
    def test_get_profile_authenticated(self):
        """Test de obtención de perfil autenticado"""
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')
        self.assertEqual(response.data['email'], 'test@example.com')
    
    def test_get_profile_unauthenticated(self):
        """Test de obtención de perfil sin autenticación"""
        self.client.force_authenticate(user=None)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ChangePasswordViewTest(APITestCase):
    """Tests para cambio de contraseña"""
    
    def setUp(self):
        self.client = APIClient()
        self.change_password_url = reverse('change-password')
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='OldPass123!'
        )
        self.client.force_authenticate(user=self.user)
    
    def test_change_password_success(self):
        """Test de cambio de contraseña exitoso"""
        payload = {
            'old_password': 'OldPass123!',
            'new_password': 'NewPass123!',
            'new_password2': 'NewPass123!'
        }
        response = self.client.post(
            self.change_password_url,
            payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verificar que la nueva contraseña funciona
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewPass123!'))
    
    def test_change_password_wrong_old_password(self):
        """Test de cambio de contraseña con contraseña anterior incorrecta"""
        payload = {
            'old_password': 'WrongOldPass',
            'new_password': 'NewPass123!',
            'new_password2': 'NewPass123!'
        }
        response = self.client.post(
            self.change_password_url,
            payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
