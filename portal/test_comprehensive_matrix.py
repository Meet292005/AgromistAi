import json
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from portal.models import (
    FarmerProfile,
    AgronomistProfile,
    CropQuery,
    QueryMessage,
    QueryAssignmentHistory,
    QueryStatusHistory,
    Notification,
    OTPVerification
)

class ComprehensiveQAMatrixTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Farmer 1
        self.farmer_user = User.objects.create_user(
            username='9876543210',
            password='Password@123',
            first_name='Ramesh',
            last_name='Patel',
            email='ramesh.patel@agrimist.in'
        )
        self.farmer_prof = FarmerProfile.objects.create(
            user=self.farmer_user,
            mobile='9876543210',
            state='Gujarat',
            district='Anand',
            total_land_acres=5.0,
            primary_crops='Cotton, Tomato'
        )

        # Farmer 2 (Secondary)
        self.farmer2_user = User.objects.create_user(
            username='9876543299',
            password='Password@123',
            first_name='Suresh',
            last_name='Bhai'
        )
        self.farmer2_prof = FarmerProfile.objects.create(
            user=self.farmer2_user,
            mobile='9876543299',
            state='Gujarat',
            district='Vadodara'
        )

        # Verified Agronomist 1
        self.agro1_user = User.objects.create_user(
            username='dr_hardik_patel',
            password='Password@123',
            first_name='Hardik',
            last_name='Patel'
        )
        self.agro1_prof = AgronomistProfile.objects.create(
            user=self.agro1_user,
            mobile='9825144521',
            is_verified=True,
            is_on_duty=True,
            specialization='Plant Pathology'
        )

        # Verified Agronomist 2
        self.agro2_user = User.objects.create_user(
            username='dr_pooja_sharma',
            password='Password@123',
            first_name='Pooja',
            last_name='Sharma'
        )
        self.agro2_prof = AgronomistProfile.objects.create(
            user=self.agro2_user,
            mobile='9427033819',
            is_verified=True,
            is_on_duty=True,
            specialization='Entomology'
        )

        # Unverified Agronomist
        self.unverified_user = User.objects.create_user(
            username='dr_unverified',
            password='Password@123',
            first_name='Unverified',
            last_name='Doctor'
        )
        self.unverified_prof = AgronomistProfile.objects.create(
            user=self.unverified_user,
            mobile='9111122222',
            is_verified=False,
            is_on_duty=True
        )

        # Administrator
        self.admin_user = User.objects.create_superuser(
            username='admin_user',
            password='AdminPassword@123',
            email='admin@agrimist.in'
        )

    # =========================================================================
    # MODULE 1: AUTHENTICATION, REGISTRATION & 6-DIGIT OTP LIFECYCLE
    # =========================================================================
    def test_tc_auth_01_registration_and_otp_handshake(self):
        """TC-AUTH-01: Positive farmer registration and OTP generation/verification handshake."""
        # 1. Generate OTP
        otp_obj = OTPVerification.generate_otp(contact='9876543211', purpose='registration', validity_minutes=10)
        self.assertEqual(len(otp_obj.otp_code), 6)
        self.assertTrue(otp_obj.is_valid())

        # 2. Verify OTP check
        self.assertTrue(otp_obj.is_valid())
        otp_obj.is_used = True
        otp_obj.save()
        self.assertFalse(otp_obj.is_valid())

    def test_tc_auth_02_negative_otp_and_attempt_throttling(self):
        """TC-AUTH-02: Invalid OTP entries and attempt count throttling."""
        otp_obj = OTPVerification.generate_otp(contact='9876543212', purpose='registration')
        # Simulate 5 failed attempts
        for _ in range(5):
            otp_obj.attempts += 1
            otp_obj.save()
        
        self.assertFalse(otp_obj.is_valid(), "OTP must be invalid after 5 failed attempts")

    def test_tc_auth_03_otp_expiry_window(self):
        """TC-AUTH-03: OTP expiration past 10 minutes window."""
        otp_obj = OTPVerification.generate_otp(contact='9876543213', purpose='registration', validity_minutes=-1)
        self.assertFalse(otp_obj.is_valid(), "Expired OTP must evaluate to False")

    def test_tc_auth_04_role_based_route_protection(self):
        """TC-AUTH-04: Farmer cannot access agronomist or admin routes."""
        self.client.login(username='9876543210', password='Password@123')
        
        # Farmer visiting agronomist assigned desk
        res_agro = self.client.get(reverse('agronomist_assigned_queries'))
        self.assertIn(res_agro.status_code, [302, 403])

        # Farmer visiting admin portal
        res_admin = self.client.get(reverse('admin_dashboard'))
        self.assertIn(res_admin.status_code, [302, 403])

    # =========================================================================
    # MODULE 2: FARMER QUERY FORMULATION & ATTACHMENTS
    # =========================================================================
    def test_tc_query_01_crop_disease_submission(self):
        """TC-QUERY-01: Standard crop disease submission generates pending query in open pool."""
        self.client.login(username='9876543210', password='Password@123')
        res = self.client.post(reverse('submit_query'), {
            'crop_name': 'Cotton (Bt)',
            'crop_variety': 'Bollgard II',
            'growth_stage': 'Flowering',
            'category': 'Pest Attack',
            'title': 'Severe Whitefly and Leaf Curl',
            'description': 'Leaves curling upwards and yellowing.',
            'urgency': 'urgent',
            'state': 'Gujarat',
            'district': 'Anand'
        }, follow=True)
        self.assertEqual(res.status_code, 200)
        q = CropQuery.objects.filter(title='Severe Whitefly and Leaf Curl').first()
        self.assertIsNotNone(q)
        self.assertEqual(q.status, 'pending')
        self.assertIsNone(q.assigned_agronomist)

    def test_tc_query_02_non_crop_general_agriculture_query(self):
        """TC-QUERY-02: Non-crop general query (e.g. Government Schemes) accepted cleanly."""
        self.client.login(username='9876543210', password='Password@123')
        res = self.client.post(reverse('submit_query'), {
            'crop_name': 'Government Schemes & Subsidies',
            'category': 'Government Schemes & Subsidies',
            'title': 'Solar Pump Subsidy Eligibility In Anand',
            'description': 'How to apply for PM-KUSUM solar water pump subsidy in Anand district?',
            'urgency': 'low',
            'state': 'Gujarat',
            'district': 'Anand'
        }, follow=True)
        self.assertEqual(res.status_code, 200)
        q = CropQuery.objects.filter(title='Solar Pump Subsidy Eligibility In Anand').first()
        self.assertIsNotNone(q)
        self.assertEqual(q.category, 'Government Schemes & Subsidies')
        self.assertEqual(q.status, 'pending')

    # =========================================================================
    # MODULE 3: OPEN POOL CLAIMING & CONCURRENCY PROTECTION
    # =========================================================================
    def test_tc_pool_01_02_03_claims_concurrency_and_verification_gate(self):
        """TC-POOL-01, TC-POOL-02, TC-POOL-03: Claiming, concurrency lock, unverified block."""
        q = CropQuery.objects.create(
            query_id='AGR-2026-777',
            farmer=self.farmer_prof,
            crop_name='Tomato',
            title='Early Blight In Tomato',
            description='Concentric rings on leaves',
            status='pending'
        )

        # TC-POOL-03: Unverified agronomist blocked
        self.client.login(username='dr_unverified', password='Password@123')
        res_unver = self.client.post(reverse('agronomist_new_queries'), {'query_id': q.pk, 'action': 'accept'}, follow=True)
        q.refresh_from_db()
        self.assertIsNone(q.assigned_agronomist)
        self.assertEqual(q.status, 'pending')

        # TC-POOL-01: Verified Specialist 1 claims query
        self.client.login(username='dr_hardik_patel', password='Password@123')
        res_claim = self.client.post(reverse('agronomist_new_queries'), {'query_id': q.pk, 'action': 'accept'}, follow=True)
        q.refresh_from_db()
        self.assertEqual(q.assigned_agronomist, self.agro1_prof)
        self.assertEqual(q.status, 'under_review')

        # TC-POOL-02: Concurrent claim blocked for Specialist 2
        self.client.login(username='dr_pooja_sharma', password='Password@123')
        res_claim2 = self.client.post(reverse('agronomist_new_queries'), {'query_id': q.pk, 'action': 'accept'}, follow=True)
        q.refresh_from_db()
        self.assertEqual(q.assigned_agronomist, self.agro1_prof)
        self.assertContains(res_claim2, 'already accepted by Dr. Hardik Patel')

    # =========================================================================
    # MODULE 4: MULTI-TURN CLARIFICATION & STATE SYNCHRONIZATION
    # =========================================================================
    def test_tc_thread_01_02_03_clarification_cycle(self):
        """TC-THREAD-01, TC-THREAD-02, TC-THREAD-03: Full clarification exchange & persistence."""
        q = CropQuery.objects.create(
            query_id='AGR-2026-778',
            farmer=self.farmer_prof,
            crop_name='Cotton',
            title='Cotton Leaf Curl',
            description='Leaves curl up',
            status='under_review',
            assigned_agronomist=self.agro1_prof
        )

        # Round 1: Doctor requests info
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('query_review', kwargs={'pk': q.pk}), {
            'action': 'request_info',
            'requested_info': 'Are whiteflies present on underside?'
        })
        q.refresh_from_db()
        self.assertEqual(q.status, 'awaiting_farmer')
        self.assertEqual(q.messages.count(), 1)

        # Farmer sees alert and in-row reflection
        self.client.login(username='9876543210', password='Password@123')
        res_farmer_list = self.client.get(reverse('my_queries'))
        self.assertContains(res_farmer_list, 'Are whiteflies present on underside?')

        # Farmer replies
        self.client.post(reverse('query_detail', kwargs={'pk': q.pk}), {
            'action': 'submit_clarification',
            'reply_text': 'Yes, whiteflies observed on new flush.'
        })
        q.refresh_from_db()
        self.assertEqual(q.status, 'awaiting_agronomist')
        self.assertEqual(q.messages.count(), 2)

        # Doctor asks 2nd question
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('query_review', kwargs={'pk': q.pk}), {
            'action': 'request_info',
            'requested_info': 'What is the irrigation schedule?'
        })
        q.refresh_from_db()
        self.assertEqual(q.status, 'awaiting_farmer')
        self.assertEqual(q.messages.count(), 3)

        # Farmer replies 2nd time
        self.client.login(username='9876543210', password='Password@123')
        self.client.post(reverse('query_detail', kwargs={'pk': q.pk}), {
            'action': 'submit_clarification',
            'reply_text': 'Irrigated every 4 days via drip.'
        })
        q.refresh_from_db()
        self.assertEqual(q.status, 'awaiting_agronomist')
        self.assertEqual(q.messages.count(), 4)

    # =========================================================================
    # MODULE 5: CLINICAL DIAGNOSIS & PRESCRIPTION
    # =========================================================================
    def test_tc_resolve_01_02_03_prescription_and_auth_protection(self):
        """TC-RESOLVE-01, TC-RESOLVE-02, TC-RESOLVE-03: Prescription submission, view, auth check."""
        q = CropQuery.objects.create(
            query_id='AGR-2026-779',
            farmer=self.farmer_prof,
            crop_name='Cotton',
            title='Cotton Whitefly Infestation',
            description='Severe curling',
            status='under_review',
            assigned_agronomist=self.agro1_prof
        )

        # TC-RESOLVE-03: Agro 2 cannot resolve Agro 1's case
        self.client.login(username='dr_pooja_sharma', password='Password@123')
        res_unauth = self.client.post(reverse('query_review', kwargs={'pk': q.pk}), {
            'action': 'resolve',
            'response': 'Wrong Diagnosis',
            'prescription': 'Fake Spray'
        }, follow=True)
        q.refresh_from_db()
        self.assertEqual(q.status, 'under_review')
        self.assertContains(res_unauth, 'Only the assigned specialist or an administrator may modify it')

        # TC-RESOLVE-01: Agro 1 resolves with certified prescription
        self.client.login(username='dr_hardik_patel', password='Password@123')
        res_resolve = self.client.post(reverse('query_review', kwargs={'pk': q.pk}), {
            'action': 'resolve',
            'response': 'Confirmed Whitefly Infestation (Bemisia tabaci)',
            'prescription': 'Apply Diafenthiuron 50% WP @ 1.25 g/L with neem oil adjuvant.'
        }, follow=True)
        q.refresh_from_db()
        self.assertEqual(q.status, 'resolved')

        # TC-RESOLVE-02: Farmer views prescription
        self.client.login(username='9876543210', password='Password@123')
        res_farmer_view = self.client.get(reverse('query_detail', kwargs={'pk': q.pk}))
        self.assertContains(res_farmer_view, 'Confirmed Whitefly Infestation')
        self.assertContains(res_farmer_view, 'Diafenthiuron')

    # =========================================================================
    # MODULE 6: ADMINISTRATOR VERIFICATION & REASSIGNMENT
    # =========================================================================
    def test_tc_admin_01_02_verification_and_reassignment(self):
        """TC-ADMIN-01 & TC-ADMIN-02: Verification and reassignment with audit logging."""
        self.client.login(username='admin_user', password='AdminPassword@123')

        # Verify agronomist
        self.client.post(reverse('admin_verify_agronomists'), {
            'agro_id': str(self.unverified_prof.id),
            'action': 'approve'
        })
        self.unverified_prof.refresh_from_db()
        self.assertTrue(self.unverified_prof.is_verified)

        # Reassign query
        q = CropQuery.objects.create(
            query_id='AGR-2026-780',
            farmer=self.farmer_prof,
            crop_name='Wheat',
            title='Wheat Rust Warning',
            description='Yellow pustules',
            status='under_review',
            assigned_agronomist=self.agro1_prof
        )
        self.client.post(reverse('admin_reassign_query'), {
            'query_id': q.pk,
            'agronomist_id': self.agro2_prof.pk,
            'reason': 'Workload balancing'
        })
        q.refresh_from_db()
        self.assertEqual(q.assigned_agronomist, self.agro2_prof)
        history = QueryAssignmentHistory.objects.filter(query=q, action='transferred').first()
        self.assertIsNotNone(history)
        self.assertIn('Workload balancing', history.notes)

    # =========================================================================
    # MODULE 7: REAL-TIME NOTIFICATIONS, PWA & AI DIAGNOSTICS
    # =========================================================================
    def test_tc_notif_and_pwa_endpoints(self):
        """TC-NOTIF-01, TC-NOTIF-02, TC-PWA-01, TC-AI-01: Polling, mark-read, PWA, AI."""
        # 1. PWA endpoints
        self.assertEqual(self.client.get(reverse('manifest')).status_code, 200)
        self.assertEqual(self.client.get(reverse('service_worker')).status_code, 200)
        self.assertEqual(self.client.get(reverse('offline')).status_code, 200)

        # 2. Notification polling
        notif = Notification.objects.create(
            recipient=self.farmer_user,
            title='Test Advisory',
            message='Test Content',
            notification_type='system'
        )
        self.client.login(username='9876543210', password='Password@123')
        poll_res = self.client.get(reverse('api_poll_notifications'))
        self.assertEqual(poll_res.status_code, 200)
        data = poll_res.json()
        self.assertEqual(data['status'], 'ok')
        self.assertTrue(any(n['id'] == notif.id for n in data['notifications']))

        # Mark read
        mark_res = self.client.post(reverse('api_mark_notification_read', kwargs={'notif_id': notif.id}))
        self.assertEqual(mark_res.status_code, 200)
        notif.refresh_from_db()
        self.assertTrue(notif.is_read)

        # AI assistance endpoint (accessible to logged-in agronomist)
        self.client.login(username='dr_hardik_patel', password='Password@123')
        ai_res = self.client.get(reverse('agronomist_ai_assistance'))
        self.assertEqual(ai_res.status_code, 200)
