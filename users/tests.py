from django.contrib.auth import get_user_model
from django.test import TestCase

from .forms import ProfileUpdateForm


class ProfilePhoneNumberTests(TestCase):
	def setUp(self):
		User = get_user_model()
		self.user = User.objects.create_user(
			username='alice',
			email='alice@example.com',
			password='test-pass-123',
		)

	def test_profile_starts_with_blank_phone_number(self):
		profile = self.user.profile
		self.assertEqual(profile.phone_number, '')

	def test_profile_update_form_accepts_valid_phone(self):
		profile = self.user.profile
		form = ProfileUpdateForm(data={'phone_number': '+1 415 555 1234'}, instance=profile)
		self.assertTrue(form.is_valid())
		saved = form.save()
		self.assertEqual(saved.phone_number, '+1 415 555 1234')

	def test_profile_update_form_rejects_invalid_phone(self):
		profile = self.user.profile
		form = ProfileUpdateForm(data={'phone_number': '123-abc-5555'}, instance=profile)
		self.assertFalse(form.is_valid())
		self.assertIn('phone_number', form.errors)
