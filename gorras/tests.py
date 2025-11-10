from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Gorra


class GorraModelTest(TestCase):
    def test_create_gorra(self):
        g = Gorra.objects.create(nombre='Gorra Test', precio='10.00', stock=5)
        self.assertEqual(str(g), 'Gorra Test - $10.00')

    def test_precio_mayor_cero(self):
        from django.core.exceptions import ValidationError
        g = Gorra(nombre='Gorra Bad', descripcion='desc', precio=0, stock=1)
        with self.assertRaises(ValidationError):
            g.full_clean()


class ViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='test@example.com', email='test@example.com', password='testpass')

    def test_home_status(self):
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)

    def test_dashboard_requires_login(self):
        resp = self.client.get(reverse('dashboard'))
        # redirect to login
        self.assertEqual(resp.status_code, 302)

    def test_login_and_dashboard(self):
        logged = self.client.login(username='test@example.com', password='testpass')
        self.assertTrue(logged)
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Gorra


class GorraModelTest(TestCase):
    def test_crear_gorra(self):
        g = Gorra.objects.create(nombre='Gorra Test', descripcion='desc', precio=10.00, stock=5)
        self.assertEqual(str(g).startswith('Gorra Test'), True)


class AuthAndCrudTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.User = get_user_model()
        self.email = 'testuser@example.com'
        self.password = 'TestPass123!'
        self.user = self.User.objects.create_user(username=self.email, email=self.email, password=self.password)

    def test_login_and_dashboard(self):
        # login
        resp = self.client.post(reverse('login'), {'email': self.email, 'password': self.password}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Bienvenido')

    def test_gorra_crud(self):
        # login first
        self.client.login(username=self.email, password=self.password)
        # create
        resp = self.client.post(reverse('gorra_create'), {'nombre': 'G1', 'descripcion': 'd', 'precio': '12.00', 'stock': '3'}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Gorra.objects.filter(nombre='G1').exists())
        g = Gorra.objects.get(nombre='G1')
        # update
        resp = self.client.post(reverse('gorra_update', args=[g.pk]), {'nombre': 'G1-EDIT', 'descripcion': 'd', 'precio': '15.00', 'stock': '4'}, follow=True)
        self.assertEqual(resp.status_code, 200)
        g.refresh_from_db()
        self.assertEqual(g.nombre, 'G1-EDIT')
        # delete
        resp = self.client.post(reverse('gorra_delete', args=[g.pk]), follow=True)
        self.assertFalse(Gorra.objects.filter(pk=g.pk).exists())

    def test_register_view(self):
        resp = self.client.post(reverse('register'), {'email': 'nuevo@example.com', 'password1': 'NewPass123!', 'password2': 'NewPass123!'}, follow=True)
        # registration redirects to login
        self.assertEqual(resp.status_code, 200)
        self.assertTrue('Registro' in ''.join([str(m) for m in resp.context.get('messages', [])]) or resp.redirect_chain != [])

    def test_populate_command(self):
        # ensure management command runs without error and creates 3 items
        from django.core.management import call_command
        call_command('populate_gorras')
        self.assertGreaterEqual(Gorra.objects.count(), 3)
