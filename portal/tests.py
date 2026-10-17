from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile

from .models import (
    FarmerProfile,
    AgronomistProfile,
    CropQuery,
    QueryMessage,
    QueryAssignmentHistory,
    QueryStatusHistory,
    Notification
)

class AgronomistModuleTests(TestCase):
    def setUp(self):
        self.client = Client()

        # 1. Create Farmer
        self.farmer_user = User.objects.create_user(
            username='9876543210',
            password='Password@123',
            first_name='Ramesh',
            last_name='Patel',
            email='ramesh.farmer@agrimist.in'
        )
        self.farmer_prof = FarmerProfile.objects.create(
            user=self.farmer_user,
            mobile='9876543210',
            state='Gujarat',
            district='Anand',
            primary_crops='Tomato, Cotton'
        )

        # 2. Create Farmer 2 (for authorization tests)
        self.farmer2_user = User.objects.create_user(
            username='9876543299',
            password='Password@123',
            first_name='Suresh',
            last_name='Bhai',
            email='suresh.farmer@agrimist.in'
        )
        self.farmer2_prof = FarmerProfile.objects.create(
            user=self.farmer2_user,
            mobile='9876543299',
            state='Gujarat',
            district='Vadodara'
        )

        # 3. Create Verified Agronomist 1
        self.agro1_user = User.objects.create_user(
            username='dr_hardik_patel',
            password='Password@123',
            first_name='Hardik',
            last_name='Patel',
            email='hardik.patel@agriuniv.in'
        )
        self.agro1_prof = AgronomistProfile.objects.create(
            user=self.agro1_user,
            mobile='9825144521',
            qualification='Ph.D. Plant Pathology',
            specialization='Fungal & Bacterial Diseases in Cotton',
            experience_years=9,
            organization='AAU Anand',
            service_location='Western Gujarat',
            is_verified=True,
            is_on_duty=True
        )

        # 4. Create Verified Agronomist 2
        self.agro2_user = User.objects.create_user(
            username='dr_pooja_sharma',
            password='Password@123',
            first_name='Pooja',
            last_name='Sharma',
            email='pooja.sharma@krishi.org'
        )
        self.agro2_prof = AgronomistProfile.objects.create(
            user=self.agro2_user,
            mobile='9427033819',
            qualification='M.Sc. Agricultural Entomology',
            specialization='Integrated Pest Management',
            experience_years=6,
            organization='KVK Vadodara',
            service_location='Central Gujarat',
            is_verified=True,
            is_on_duty=True
        )

        # 5. Create Unverified Agronomist
        self.unverified_agro_user = User.objects.create_user(
            username='dr_unverified',
            password='Password@123',
            first_name='Unverified',
            last_name='Doc',
            email='unverified@agriuniv.in'
        )
        self.unverified_agro_prof = AgronomistProfile.objects.create(
            user=self.unverified_agro_user,
            mobile='9111122222',
            qualification='B.Sc. Agriculture',
            specialization='General Agronomy',
            experience_years=2,
            organization='Private Consultant',
            is_verified=False,
            is_on_duty=True
        )

        # 6. Create Administrator
        self.admin_user = User.objects.create_superuser(
            username='admin_user',
            password='AdminPassword@123',
            email='admin@agrimist.in',
            first_name='Platform',
            last_name='Admin'
        )

        # 7. Helper to create standard sample query
        self.sample_query = CropQuery.objects.create(
            query_id='AGR-2026-901',
            farmer=self.farmer_prof,
            farmer_name=self.farmer_user.get_full_name(),
            crop_name='Tomato',
            crop_variety='Abhinav',
            category='Leaf Spots',
            growth_stage='Flowering',
            title='Severe concentric brown spots on lower leaves',
            description='Target-like lesions spreading after heavy rain.',
            location='Anand, Gujarat',
            urgency='urgent',
            status='pending'
        )

    # =========================================================================
    # SECTION A: Multi-Agronomist Accounts & Verification Enforcement
    # =========================================================================
    def test_unverified_agronomist_cannot_claim_queries(self):
        """Unverified agronomist cannot claim queries or formulate prescriptions."""
        self.client.login(username='dr_unverified', password='Password@123')

        # Attempt to claim
        response = self.client.post(reverse('agronomist_new_queries'), {
            'query_id': self.sample_query.pk,
            'action': 'accept'
        }, follow=True)

        self.sample_query.refresh_from_db()
        self.assertIsNone(self.sample_query.assigned_agronomist)
        self.assertEqual(self.sample_query.status, 'pending')
        self.assertContains(response, 'pending administrative verification')

        # Attempt to resolve
        response2 = self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'resolve',
            'prescription': 'Apply Mancozeb',
            'response': 'Early Blight'
        }, follow=True)

        self.sample_query.refresh_from_db()
        self.assertNotEqual(self.sample_query.status, 'resolved')
        self.assertContains(response2, 'pending administrative verification')

    def test_admin_can_verify_and_reject_agronomist(self):
        """Admin can approve or reject agronomist verification applications."""
        self.client.login(username='admin_user', password='AdminPassword@123')

        # Verify agronomist
        response = self.client.post(reverse('admin_verify_agronomists'), {
            'agro_id': str(self.unverified_agro_prof.id),
            'action': 'approve'
        }, follow=True)

        self.unverified_agro_prof.refresh_from_db()
        self.assertTrue(self.unverified_agro_prof.is_verified)
        self.assertContains(response, 'verified and granted expert diagnostic privileges')

        # Verify notification was sent to agronomist
        notif = Notification.objects.filter(recipient=self.unverified_agro_user, notification_type='system').first()
        self.assertIsNotNone(notif)
        self.assertIn('Verified', notif.title)

    def test_agronomist_toggle_duty(self):
        """Agronomist can toggle active on_duty diagnostic status."""
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.assertTrue(self.agro1_prof.is_on_duty)

        # Toggle to Off Duty
        response = self.client.post(reverse('agronomist_dashboard'), {'action': 'toggle_duty'}, follow=True)
        self.agro1_prof.refresh_from_db()
        self.assertFalse(self.agro1_prof.is_on_duty)
        self.assertContains(response, 'Off Duty')

        # Toggle back to On Duty
        self.client.post(reverse('agronomist_dashboard'), {'action': 'toggle_duty'}, follow=True)
        self.agro1_prof.refresh_from_db()
        self.assertTrue(self.agro1_prof.is_on_duty)

    # =========================================================================
    # SECTION B: Query Assignment & Concurrency Protection
    # =========================================================================
    def test_agronomist_can_claim_query_from_pool(self):
        """Verified agronomist can claim an open query; audit history and notifications are logged."""
        self.client.login(username='dr_hardik_patel', password='Password@123')

        response = self.client.post(reverse('agronomist_new_queries'), {
            'query_id': self.sample_query.pk,
            'action': 'accept'
        }, follow=True)

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.assigned_agronomist, self.agro1_prof)
        self.assertEqual(self.sample_query.status, 'under_review')

        # Verify assignment history logged
        assign_log = QueryAssignmentHistory.objects.filter(query=self.sample_query, action='claimed').first()
        self.assertIsNotNone(assign_log)
        self.assertEqual(assign_log.agronomist, self.agro1_prof)

        # Verify status history logged
        status_log = QueryStatusHistory.objects.filter(query=self.sample_query, new_status='under_review').first()
        self.assertIsNotNone(status_log)

        # Verify notification sent to farmer
        farmer_notif = Notification.objects.filter(recipient=self.farmer_user, query=self.sample_query).first()
        self.assertIsNotNone(farmer_notif)
        self.assertEqual(farmer_notif.notification_type, 'assignment')

    def test_concurrent_claim_prevention(self):
        """Once Agronomist 1 claims a query, Agronomist 2 cannot claim it simultaneously."""
        # Agro 1 claims query
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('agronomist_new_queries'), {
            'query_id': self.sample_query.pk,
            'action': 'accept'
        })
        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.assigned_agronomist, self.agro1_prof)

        # Agro 2 attempts to claim same query
        self.client.login(username='dr_pooja_sharma', password='Password@123')
        response = self.client.post(reverse('agronomist_new_queries'), {
            'query_id': self.sample_query.pk,
            'action': 'accept'
        }, follow=True)

        self.sample_query.refresh_from_db()
        # Assignment MUST remain with Agro 1
        self.assertEqual(self.sample_query.assigned_agronomist, self.agro1_prof)
        self.assertContains(response, 'already accepted by Dr. Hardik Patel')

    def test_agronomist_decline_and_transfer_query(self):
        """Agronomist can decline a case or transfer it back to open pool."""
        self.sample_query.assigned_agronomist = self.agro1_prof
        self.sample_query.status = 'under_review'
        self.sample_query.save()

        self.client.login(username='dr_hardik_patel', password='Password@123')
        response = self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'transfer_case'
        }, follow=True)

        self.sample_query.refresh_from_db()
        self.assertIsNone(self.sample_query.assigned_agronomist)
        self.assertEqual(self.sample_query.status, 'pending')
        self.assertEqual(self.sample_query.assignment_mode, 'transferred')

    # =========================================================================
    # SECTION C: Multi-Round Persistent Conversation & State Management
    # =========================================================================
    def test_multi_round_clarification_loop_preserves_all_messages(self):
        """
        Tests multi-turn persistent conversation:
        1. Agronomist requests clarification (Round 1) -> awaiting_farmer
        2. Farmer replies (Round 1) -> awaiting_agronomist
        3. Agronomist requests clarification (Round 2) -> awaiting_farmer
        4. Farmer replies with photo (Round 2) -> awaiting_agronomist
        5. Agronomist resolves with prescription -> resolved
        All messages preserved in QueryMessage without overwriting!
        """
        # Claim case first
        self.sample_query.assigned_agronomist = self.agro1_prof
        self.sample_query.status = 'under_review'
        self.sample_query.save()

        # Step 1: Agronomist requests clarification Round 1
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'request_info',
            'requested_info': 'Please specify if concentric rings are visible on fruit or only foliage.'
        })

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'awaiting_farmer')
        self.assertEqual(self.sample_query.messages.count(), 1)
        m1 = self.sample_query.messages.first()
        self.assertEqual(m1.sender_role, 'agronomist')
        self.assertEqual(m1.message_type, 'clarification_request')

        # Step 2: Farmer replies Round 1
        self.client.login(username='9876543210', password='Password@123')
        self.client.post(reverse('query_detail', kwargs={'pk': self.sample_query.pk}), {
            'action': 'submit_clarification',
            'reply_text': 'Spots are strictly on lower foliage. Fruits currently appear clean.'
        })

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'awaiting_agronomist')
        self.assertEqual(self.sample_query.messages.count(), 2)
        m2 = self.sample_query.messages.order_by('created_at')[1]
        self.assertEqual(m2.sender_role, 'farmer')
        self.assertEqual(m2.message_type, 'farmer_reply')

        # Step 3: Agronomist requests clarification Round 2
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'request_info',
            'requested_info': 'Did you spray any contact fungicide in the last 7 days?'
        })

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'awaiting_farmer')
        self.assertEqual(self.sample_query.messages.count(), 3)

        # Step 4: Farmer replies Round 2 with dummy image attachment
        self.client.login(username='9876543210', password='Password@123')
        test_img = SimpleUploadedFile("leaf_test.jpg", b"\x00\x01\x02\x03", content_type="image/jpeg")
        self.client.post(reverse('query_detail', kwargs={'pk': self.sample_query.pk}), {
            'action': 'submit_clarification',
            'reply_text': 'No fungicide in last 7 days. Uploaded close-up leaf picture.',
            'reply_image': test_img
        })

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'awaiting_agronomist')
        self.assertEqual(self.sample_query.messages.count(), 4)
        m4 = self.sample_query.messages.order_by('created_at')[3]
        self.assertTrue(bool(m4.attachment))

        # Step 5: Agronomist signs prescription and resolves query
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'resolve',
            'response': 'Confirmed Alternaria Early Blight (Alternaria solani)',
            'prescription': '1. Spray Mancozeb 75% WP @ 2.5g/L water.\n2. Ensure proper row drainage.'
        })

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'resolved')
        self.assertEqual(self.sample_query.messages.count(), 5)

        # Verify all 5 messages are preserved chronologically without overwriting
        messages_text = [m.message for m in self.sample_query.messages.all()]
        self.assertIn('concentric rings', messages_text[0])
        self.assertIn('strictly on lower foliage', messages_text[1])
        self.assertIn('last 7 days', messages_text[2])
        self.assertIn('close-up leaf picture', messages_text[3])
        self.assertIn('Alternaria solani', messages_text[4])

        # Verify complete status history chain
        status_transitions = list(self.sample_query.status_history.order_by('created_at').values_list('new_status', flat=True))
        self.assertEqual(status_transitions, ['awaiting_farmer', 'awaiting_agronomist', 'awaiting_farmer', 'awaiting_agronomist', 'resolved'])

    # =========================================================================
    # SECTION D: Object-Level Authorization & Security
    # =========================================================================
    def test_non_assigned_agronomist_cannot_resolve_or_modify_case(self):
        """An agronomist cannot resolve or request info on a case assigned to another agronomist."""
        self.sample_query.assigned_agronomist = self.agro1_prof
        self.sample_query.status = 'under_review'
        self.sample_query.save()

        # Log in as Agro 2 and attempt to resolve Agro 1's case
        self.client.login(username='dr_pooja_sharma', password='Password@123')
        response = self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'resolve',
            'prescription': 'Malicious overwrite',
            'response': 'Wrong Diagnosis'
        }, follow=True)

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'under_review')
        self.assertNotEqual(self.sample_query.expert_prescription, 'Malicious overwrite')
        self.assertContains(response, 'Only the assigned specialist or an administrator may modify it')

    # =========================================================================
    # SECTION E: In-App Targeted Notifications & Read Receipts
    # =========================================================================
    def test_notifications_lifecycle(self):
        """Tests targeted generation of notifications and mark-as-read receipt tracking."""
        # Create notification for Farmer
        n_farmer = Notification.objects.create(
            recipient=self.farmer_user,
            actor=self.agro1_user,
            query=self.sample_query,
            notification_type='clarification_request',
            title='Clarification Needed',
            message='Please send field dosage notes.'
        )

        # Create notification for Agro 1
        n_agro = Notification.objects.create(
            recipient=self.agro1_user,
            actor=self.farmer_user,
            query=self.sample_query,
            notification_type='farmer_reply',
            title='Farmer Replied',
            message='Farmer provided dose notes.'
        )

        # Farmer views notifications
        self.client.login(username='9876543210', password='Password@123')
        response = self.client.get(reverse('notifications'))
        self.assertContains(response, 'Clarification Needed')
        self.assertNotContains(response, 'Farmer Replied')  # Agro's notification not leaked to farmer

        # Mark single notification as read
        self.assertFalse(n_farmer.is_read)
        self.client.get(reverse('mark_notification_read', kwargs={'notif_id': n_farmer.id}))
        n_farmer.refresh_from_db()
        self.assertTrue(n_farmer.is_read)

        # Mark all as read
        n_farmer2 = Notification.objects.create(
            recipient=self.farmer_user,
            title='Advisory Alert',
            message='Weather update'
        )
        self.assertFalse(n_farmer2.is_read)
        self.client.post(reverse('notifications'), {'action': 'mark_all_read'})
        n_farmer2.refresh_from_db()
        self.assertTrue(n_farmer2.is_read)

    # =========================================================================
    # SECTION F: Farmer Workflow Regression Tests
    # =========================================================================
    def test_farmer_submit_query_and_view_detail(self):
        """Farmer can submit inquiry and see live dashboard and status changes."""
        self.client.login(username='9876543210', password='Password@123')

        response = self.client.post(reverse('submit_query'), {
            'crop_name': 'Cotton (Bt)',
            'crop_variety': 'Bollgard II',
            'growth_stage': 'Vegetative',
            'category': 'Pest Attack',
            'title': 'Whitefly swarm on underside of leaves',
            'description': 'Leaves curling and honeydew mold forming.',
            'urgency': 'urgent',
            'state': 'Gujarat',
            'district': 'Anand'
        }, follow=True)

        self.assertEqual(response.status_code, 200)
        new_q = CropQuery.objects.filter(crop_name='Cotton (Bt)').first()
        self.assertIsNotNone(new_q)
        self.assertIn(new_q.status, ['pending', 'under_review'])

        # Farmer dashboard metrics reflect live query
        dash_res = self.client.get(reverse('farmer_dashboard'))
        self.assertContains(dash_res, 'Whitefly swarm')

    # =========================================================================
    # SECTION G: Administrator Query Reassignment & Audit Logging
    # =========================================================================
    def test_admin_can_reassign_query(self):
        """Administrator can reassign a query between agronomists with audit logging."""
        self.sample_query.assigned_agronomist = self.agro1_prof
        self.sample_query.status = 'under_review'
        self.sample_query.save()

        self.client.login(username='admin_user', password='AdminPassword@123')
        response = self.client.post(reverse('admin_reassign_query'), {
            'query_id': self.sample_query.pk,
            'agronomist_id': self.agro2_prof.pk,
            'reason': 'Specialization re-alignment'
        }, follow=True)

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.assigned_agronomist, self.agro2_prof)

        # Verify audit history
        reassign_log = QueryAssignmentHistory.objects.filter(query=self.sample_query, action='transferred').first()
        self.assertIsNotNone(reassign_log)
        self.assertIn('Specialization re-alignment', reassign_log.notes)

        # Verify notification sent to new agronomist
        agro2_notif = Notification.objects.filter(recipient=self.agro2_user, notification_type='reassigned').first()
        self.assertIsNotNone(agro2_notif)

    def test_farmer_query_submission_stays_unassigned_until_claimed(self):
        """Farmer submits query -> stays unassigned in open pool -> second agronomist can claim it."""
        self.client.login(username='9876543210', password='Password@123')
        res = self.client.post(reverse('submit_query'), {
            'crop': 'Tomato',
            'title': 'Yellow mosaic virus symptoms',
            'description': 'Yellow patches observed on upper foliage',
            'category': 'Viral Disease',
            'urgency': 'moderate',
            'state': 'Gujarat',
            'district': 'Anand'
        }, follow=True)

        self.assertEqual(res.status_code, 200)
        q = CropQuery.objects.filter(title='Yellow mosaic virus symptoms').first()
        self.assertIsNotNone(q)
        # Query must be unassigned and pending in the open pool
        self.assertIsNone(q.assigned_agronomist)
        self.assertEqual(q.status, 'pending')

        # Agronomist 2 (Dr. Pooja Sharma) logs in and claims it
        self.client.login(username='dr_pooja_sharma', password='Password@123')
        claim_res = self.client.post(reverse('agronomist_new_queries'), {
            'query_id': q.pk,
            'action': 'accept'
        }, follow=True)

        q.refresh_from_db()
        self.assertEqual(q.assigned_agronomist, self.agro2_prof)
        self.assertEqual(q.status, 'under_review')
        self.assertContains(claim_res, 'accepted')

        # Agronomist 2 requests info and stays on query review page
        req_res = self.client.post(reverse('query_review', kwargs={'pk': q.pk}), {
            'action': 'request_info',
            'requested_info': 'Are whiteflies visible on leaf undersides?'
        }, follow=True)

        q.refresh_from_db()
        self.assertEqual(q.status, 'awaiting_farmer')
        self.assertContains(req_res, 'Clarification request dispatched to farmer')

    def test_awaiting_info_workflow_and_farmer_notifications(self):
        """
        Verify:
        1. When agronomist requests info, query is strictly listed in 'Awaiting Information' queue.
        2. Farmer dashboard shows prominent clarification alert with direct reply link.
        3. Farmer query detail shows doctor's exact question and in-place reply form.
        4. Farmer replies -> query transitions to awaiting_agronomist and leaves awaiting_info queue.
        5. Once resolved, query NEVER appears in awaiting_info queue.
        """
        self.sample_query.assigned_agronomist = self.agro1_prof
        self.sample_query.status = 'under_review'
        self.sample_query.save()

        # Step 1: Agronomist requests clarification
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'request_info',
            'requested_info': 'Please check if dark concentric rings appear on lower stems.'
        })

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'awaiting_farmer')
        self.assertEqual(self.sample_query.info_requested, 'Please check if dark concentric rings appear on lower stems.')

        # Verify listed in Agronomist's Awaiting Info queue
        awaiting_res = self.client.get(reverse('agronomist_awaiting_info'))
        self.assertEqual(awaiting_res.status_code, 200)
        self.assertContains(awaiting_res, self.sample_query.title)
        self.assertContains(awaiting_res, 'dark concentric rings appear on lower stems')

        # Step 2: Farmer views dashboard and sees prominent alert
        self.client.login(username='9876543210', password='Password@123')
        farmer_dash = self.client.get(reverse('farmer_dashboard'))
        self.assertEqual(farmer_dash.status_code, 200)
        self.assertContains(farmer_dash, 'Specialist Question Awaiting Your Reply')
        self.assertContains(farmer_dash, 'Provide Details & Photos Now')

        # Step 3: Farmer views query detail and sees doctor's question & in-place reply form
        detail_res = self.client.get(reverse('query_detail', kwargs={'pk': self.sample_query.pk}))
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, 'Action Required from You')
        self.assertContains(detail_res, 'dark concentric rings appear on lower stems')
        self.assertContains(detail_res, 'submit_clarification')

        # Step 4: Farmer replies to the doctor
        reply_res = self.client.post(reverse('query_detail', kwargs={'pk': self.sample_query.pk}), {
            'action': 'submit_clarification',
            'reply_text': 'Checked stems today. No concentric rings, only light brown marks.'
        }, follow=True)
        self.assertEqual(reply_res.status_code, 200)

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'awaiting_agronomist')
        self.assertEqual(self.sample_query.farmer_reply_info, 'Checked stems today. No concentric rings, only light brown marks.')

        # Step 5: Verify case is NO LONGER in agronomist's Awaiting Info queue
        self.client.login(username='dr_hardik_patel', password='Password@123')
        awaiting_after_reply = self.client.get(reverse('agronomist_awaiting_info'))
        self.assertNotContains(awaiting_after_reply, self.sample_query.title)

        # But case is in My Assigned with Clarification Received indicator
        assigned_res = self.client.get(reverse('agronomist_assigned_queries'))
        self.assertContains(assigned_res, self.sample_query.title)
        self.assertContains(assigned_res, 'Clarification Received')

        # Step 6: Agronomist resolves case
        self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'resolve',
            'response': 'Early Blight confirmed. Foliar treatment recommended.',
            'prescription': 'Spray Mancozeb 75% WP @ 2g/L.'
        })

        self.sample_query.refresh_from_db()
        self.assertEqual(self.sample_query.status, 'resolved')

        # Resolved query MUST NEVER appear in awaiting_info
        awaiting_after_resolve = self.client.get(reverse('agronomist_awaiting_info'))
        self.assertNotContains(awaiting_after_resolve, self.sample_query.title)

    def test_in_row_question_reflection_in_farmer_my_queries(self):
        """Verify that specialist's question appears directly in the farmer's My Questions list row."""
        # 1. Agronomist requests clarification
        self.client.login(username='dr_hardik_patel', password='Password@123')
        self.client.post(reverse('query_review', kwargs={'pk': self.sample_query.pk}), {
            'action': 'request_info',
            'requested_info': 'Are leaves turning yellow from the bottom up or from new shoots?'
        })

        # 2. Farmer visits /farmer/queries/
        self.client.login(username='9876543210', password='Password@123')
        res = self.client.get(reverse('my_queries'))
        self.assertEqual(res.status_code, 200)

        # 3. Verify in-row reflection displays doctor's question and direct answer button
        self.assertContains(res, 'Specialist requested additional details')
        self.assertContains(res, 'Action Needed')
        self.assertContains(res, 'asks:')
        self.assertContains(res, 'Are leaves turning yellow from the bottom up or from new shoots?')
        self.assertContains(res, 'Answer Question Now')

        # 4. Verify filter for awaiting_farmer works
        res_filtered = self.client.get(reverse('my_queries') + '?status=awaiting_farmer')
        self.assertEqual(res_filtered.status_code, 200)
        self.assertContains(res_filtered, self.sample_query.title)

    def test_live_notifications_api_poll_and_mark_read(self):
        """Verify the JSON polling and mark-as-read endpoints for real-time pop-up alerts."""
        # Create a notification for farmer
        notif = Notification.objects.create(
            recipient=self.farmer_user,
            actor=self.agro1_user,
            title='Specialist Clarification Requested',
            message='Dr. Hardik Patel requested additional information.',
            notification_type='clarification',
            link=f'/farmer/queries/{self.sample_query.pk}/#clarificationNoticeBox'
        )

        self.client.login(username='9876543210', password='Password@123')

        # 1. Poll notifications API
        poll_res = self.client.get(reverse('api_poll_notifications'))
        self.assertEqual(poll_res.status_code, 200)
        data = poll_res.json()
        self.assertEqual(data['status'], 'ok')
        self.assertGreaterEqual(data['unread_count'], 1)
        found = any(n['id'] == notif.id and n['type'] == 'clarification' for n in data['notifications'])
        self.assertTrue(found)

        # 2. Mark notification as read
        mark_res = self.client.post(reverse('api_mark_notification_read', kwargs={'notif_id': notif.id}))
        self.assertEqual(mark_res.status_code, 200)
        self.assertEqual(mark_res.json()['status'], 'ok')

        notif.refresh_from_db()
        self.assertTrue(notif.is_read)

        # 3. Poll again - unread count should reflect read state
        poll_res2 = self.client.get(reverse('api_poll_notifications'))
        data2 = poll_res2.json()
        self.assertFalse(any(n['id'] == notif.id for n in data2['notifications']))



