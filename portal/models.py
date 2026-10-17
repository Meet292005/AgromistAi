from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import random

class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile')
    mobile = models.CharField(max_length=15)
    farm_name = models.CharField(max_length=150, blank=True, default='')
    state = models.CharField(max_length=100, default='Gujarat')
    district = models.CharField(max_length=100, default='Bhavnagar')
    preferred_language = models.CharField(max_length=20, default='en')
    total_land_acres = models.DecimalField(max_digits=5, decimal_places=2, default=5.0)
    primary_crops = models.CharField(max_length=255, default='Tomato')
    soil_type = models.CharField(max_length=100, blank=True, default='Alluvial / Black Cotton')
    irrigation_type = models.CharField(max_length=100, blank=True, default='Borewell & Drip Irrigation')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        farm_display = f" - {self.farm_name}" if self.farm_name else ""
        return f"Farmer: {self.user.get_full_name() or self.user.username}{farm_display} ({self.district})"


class AgronomistProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='agronomist_profile')
    mobile = models.CharField(max_length=15)
    qualification = models.CharField(max_length=150, default='M.Sc. in Plant Pathology')
    specialization = models.CharField(max_length=150, default='Entomology & Pest Diagnostics')
    experience_years = models.PositiveIntegerField(default=7)
    organization = models.CharField(max_length=200, default='Krishi Vigyan Kendra (KVK)')
    service_location = models.CharField(max_length=150, default='Western Maharashtra Zone')
    is_verified = models.BooleanField(default=False)
    is_on_duty = models.BooleanField(default=True)
    languages = models.CharField(max_length=150, default='en,hi,gu')
    specialty_crops = models.CharField(max_length=255, default='Cotton, Tomato, Wheat, Rice, Vegetables')
    max_active_cases = models.PositiveIntegerField(default=15)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Agronomist: Dr. {self.user.get_full_name() or self.user.username} - {self.specialization}"


class OTPVerification(models.Model):
    """
    Manages 6-digit OTP codes for account registration and password resets.
    """
    PURPOSE_CHOICES = [
        ('registration', 'Registration Verification'),
        ('password_reset', 'Password Reset'),
    ]

    contact = models.CharField(max_length=255, db_index=True)  # Email or Mobile
    otp_code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=30, choices=PURPOSE_CHOICES, default='registration')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    attempts = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    @classmethod
    def generate_otp(cls, contact, purpose='registration', validity_minutes=10):
        # Invalidate previous unused OTPs for this contact and purpose
        cls.objects.filter(contact=contact, purpose=purpose, is_used=False).update(is_used=True)

        code = f"{random.randint(100000, 999999)}"
        expires_at = timezone.now() + timedelta(minutes=validity_minutes)
        return cls.objects.create(
            contact=contact,
            otp_code=code,
            purpose=purpose,
            expires_at=expires_at
        )

    def is_valid(self):
        return (not self.is_used) and (timezone.now() <= self.expires_at) and (self.attempts < 5)

    def __str__(self):
        return f"[{self.purpose.upper()}] {self.contact} - {self.otp_code} (Valid: {self.is_valid()})"


class CropQuery(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review / Open Pool'),
        ('under_review', 'Under Review'),
        ('awaiting_farmer', 'Awaiting Farmer Information'),
        ('awaiting_agronomist', 'Awaiting Specialist Action'),
        ('resolved', 'Resolved'),
        ('escalated', 'Escalated'),
        ('closed', 'Closed'),
        ('ai_assistance', 'AI Assistance'),
        ('error', 'Error / Rejected'),
    ]

    URGENCY_CHOICES = [
        ('low', 'Low / Preventive Inquiry'),
        ('moderate', 'Moderate (Symptoms present on some plants)'),
        ('urgent', 'Urgent (Fast spreading, potential crop loss)'),
    ]

    query_id = models.CharField(max_length=20, unique=True)
    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='queries', null=True, blank=True)
    farmer_name = models.CharField(max_length=120, default='Farmer')
    crop_name = models.CharField(max_length=100, default='Cotton (Bt)')
    crop_variety = models.CharField(max_length=100, blank=True, default='Bollgard II')
    category = models.CharField(max_length=100, default='Leaf Curl & Pest Attack')
    growth_stage = models.CharField(max_length=80, default='Flowering Stage')
    title = models.CharField(max_length=250)
    description = models.TextField()
    location = models.CharField(max_length=150, default='Nashik, Maharashtra')
    previous_treatments = models.TextField(blank=True)
    urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='moderate')
    affected_parts = models.CharField(max_length=150, blank=True, default='Leaves')
    image = models.ImageField(upload_to='crop_queries/', null=True, blank=True)
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='pending')
    ASSIGNMENT_CHOICES = [
        ('auto', 'Auto-Dispatched by AI Matching'),
        ('claimed', 'Claimed from Desk Pool'),
        ('transferred', 'Transferred by Specialist'),
        ('pending', 'Pending Assignment Pool')
    ]

    assigned_agronomist = models.ForeignKey(AgronomistProfile, on_delete=models.SET_NULL, null=True, blank=True)
    assignment_mode = models.CharField(max_length=20, choices=ASSIGNMENT_CHOICES, default='pending')
    assigned_at = models.DateTimeField(null=True, blank=True)
    info_requested = models.TextField(blank=True, default='')
    farmer_reply_info = models.TextField(blank=True, default='')
    farmer_reply_image = models.ImageField(upload_to='crop_queries/replies/', null=True, blank=True)
    farmer_replied_at = models.DateTimeField(null=True, blank=True)
    expert_response = models.TextField(blank=True)
    expert_prescription = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.query_id}] {self.crop_name} - {self.title[:40]}"

    @property
    def id_display(self):
        return self.query_id

    @property
    def crop(self):
        return self.crop_name

    @property
    def crop_slug(self):
        name = (self.crop_name or '').lower()
        if 'tomato' in name:
            return 'tomato'
        elif 'cotton' in name:
            return 'cotton'
        elif 'wheat' in name:
            return 'wheat'
        elif 'rice' in name or 'paddy' in name:
            return 'rice'
        return 'other'

    @property
    def stage(self):
        return self.growth_stage

    @property
    def district(self):
        return self.location

    @property
    def farmer_display(self):
        return self.farmer_name or (self.farmer.user.get_full_name() if self.farmer and self.farmer.user else 'Farmer')

    @property
    def date(self):
        return self.created_at.strftime('%d %b %Y') if self.created_at else ''

    @property
    def status_slug(self):
        return self.status

    @property
    def treatment_history(self):
        return self.previous_treatments

    @property
    def requested(self):
        return self.info_requested or 'Awaiting clarifying photos or details from farmer.'

    @property
    def has_farmer_replied(self):
        return bool(self.farmer_reply_info or self.farmer_reply_image or self.messages.filter(sender_role='farmer').exists())


class QueryMessage(models.Model):
    """
    Persistent multi-turn conversation thread between farmer, agronomist, and system.
    Preserves complete message history without overwriting previous clarifications.
    """
    SENDER_ROLE_CHOICES = [
        ('farmer', 'Farmer'),
        ('agronomist', 'Agronomist Specialist'),
        ('admin', 'Administrator'),
        ('system', 'System Advisory'),
    ]

    MESSAGE_TYPE_CHOICES = [
        ('general', 'General Message'),
        ('clarification_request', 'Clarification Request'),
        ('farmer_reply', 'Farmer Clarification'),
        ('prescription', 'Expert Prescription & Advisory'),
        ('status_update', 'Status Update Note'),
    ]

    query = models.ForeignKey(CropQuery, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_query_messages')
    sender_role = models.CharField(max_length=20, choices=SENDER_ROLE_CHOICES, default='farmer')
    message_type = models.CharField(max_length=30, choices=MESSAGE_TYPE_CHOICES, default='general')
    message = models.TextField()
    attachment = models.ImageField(upload_to='crop_queries/messages/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.sender_role.upper()}] on #{self.query.query_id}: {self.message[:40]}"


class QueryAssignmentHistory(models.Model):
    """
    Audit log of all query claim, assignment, reassignment, and transfer events.
    """
    ACTION_CHOICES = [
        ('claimed', 'Claimed by Specialist'),
        ('assigned', 'Assigned by Administrator / AI'),
        ('transferred', 'Transferred / Reassigned'),
        ('declined', 'Declined by Specialist'),
        ('released', 'Released to Open Pool'),
    ]

    query = models.ForeignKey(CropQuery, on_delete=models.CASCADE, related_name='assignment_history')
    agronomist = models.ForeignKey(AgronomistProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='assignment_records')
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=25, choices=ACTION_CHOICES, default='claimed')
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"#{self.query.query_id} {self.action} by {self.actor or 'System'} at {self.created_at}"


class QueryStatusHistory(models.Model):
    """
    Audit trail tracking state transitions across the query lifecycle.
    """
    query = models.ForeignKey(CropQuery, on_delete=models.CASCADE, related_name='status_history')
    previous_status = models.CharField(max_length=30)
    new_status = models.CharField(max_length=30)
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    reason = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"#{self.query.query_id}: {self.previous_status} -> {self.new_status}"


class Notification(models.Model):
    """
    In-app database-backed notification system for farmers, agronomists, and administrators.
    """
    NOTIFICATION_TYPES = [
        ('assignment', 'Case Assignment'),
        ('clarification_request', 'Information Requested'),
        ('farmer_reply', 'Farmer Clarification Received'),
        ('prescription', 'Prescription Available'),
        ('resolved', 'Case Resolved'),
        ('reassigned', 'Case Reassigned'),
        ('system', 'System Advisory'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='triggered_notifications')
    query = models.ForeignKey(CropQuery, on_delete=models.CASCADE, null=True, blank=True, related_name='related_notifications')
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES, default='system')
    title = models.CharField(max_length=255)
    message = models.TextField()
    link = models.CharField(max_length=255, default='#')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification to {self.recipient.username}: {self.title} (Read: {self.is_read})"


# ==========================================
# AI Model Storage & Diagnostics Architecture
# ==========================================

class AIDiseaseDiagnosis(models.Model):
    """
    Stores AI model predictions from uploaded crop leaf images.
    """
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ai_diagnoses')
    crop_name = models.CharField(max_length=100, default='Tomato')
    detected_disease = models.CharField(max_length=150, default='Early Blight')
    confidence_score = models.FloatField(default=0.92)
    severity_level = models.CharField(max_length=50, default='Moderate')
    image_url = models.CharField(max_length=255, blank=True)
    symptoms = models.TextField(blank=True)
    recommended_treatment = models.TextField(blank=True)
    model_version = models.CharField(max_length=100, default='AgriVision-ResNet-v2.1')
    raw_model_output = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"AI Diagnosis: {self.crop_name} - {self.detected_disease} ({self.confidence_score * 100:.1f}%)"


class AIChatSession(models.Model):
    """
    Farmer conversational session with AgriMist AI Agronomist chatbot.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_chat_sessions')
    session_id = models.CharField(max_length=64, unique=True)
    title = models.CharField(max_length=200, default='New Agronomy Conversation')
    crop_context = models.CharField(max_length=100, blank=True, default='General')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Chat [{self.session_id[:8]}] - {self.title} ({self.user.username})"


class AIChatMessage(models.Model):
    """
    Individual chat messages in an AI Agronomist conversation.
    """
    SENDER_CHOICES = [
        ('user', 'Farmer'),
        ('ai', 'AI Agronomist'),
        ('system', 'System Advisory'),
    ]

    session = models.ForeignKey(AIChatSession, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=15, choices=SENDER_CHOICES, default='user')
    content = models.TextField()
    sources_cited = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.sender.upper()}]: {self.content[:35]}..."
