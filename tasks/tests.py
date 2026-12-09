from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='test-password',
        )
        self.task = Task.objects.create(
            title='Test task',
            description='Test description',
            user=self.user,
        )
        self.client.force_login(self.user)

    def test_task_detail_uses_existing_template(self):
        response = self.client.get(
            reverse('task_detail', args=[self.task.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test task')

    def test_task_detail_is_limited_to_owner(self):
        another_user = User.objects.create_user(
            username='another',
            password='test-password',
        )
        other_task = Task.objects.create(
            title='Private task',
            user=another_user,
        )

        response = self.client.get(
            reverse('task_detail', args=[other_task.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_complete_and_delete_require_post(self):
        complete_url = reverse('complete_task', args=[self.task.id])
        delete_url = reverse('delete_task', args=[self.task.id])

        self.assertEqual(
            self.client.get(complete_url).status_code,
            405,
        )
        self.assertEqual(
            self.client.get(delete_url).status_code,
            405,
        )

    def test_signin_redirects_to_tasks(self):
        self.client.logout()

        response = self.client.post(
            reverse('signin'),
            {
                'username': 'testuser',
                'password': 'test-password',
            },
        )

        self.assertRedirects(response, reverse('tasks'))
        tasks_response = self.client.get(response.url)
        self.assertEqual(tasks_response.status_code, 200)
