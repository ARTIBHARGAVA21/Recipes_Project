
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient

class SimpleApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.creator = User.objects.create_user(username='creator', password='pass')
        self.creator.profile.role = 'creator'
        self.creator.profile.save()
        self.viewer = User.objects.create_user(username='viewer', password='pass')
        self.viewer.profile.role = 'viewer'
        self.viewer.profile.save()

    def test_create_ingredient_by_creator(self):
        self.client.force_authenticate(self.creator)
        resp = self.client.post('/api/ingredients/', {'name':'Salt'})
        self.assertEqual(resp.status_code, 201)

    def test_view_recipes_list(self):
        resp = self.client.get('/api/recipes/')
        self.assertEqual(resp.status_code, 200)
