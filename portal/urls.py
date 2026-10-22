from django.urls import path
from . import views

urlpatterns = [
    # 1. Landing & Authentication
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('resend-otp/', views.resend_otp_view, name='resend_otp'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('password-reset/', views.forgot_password_view, name='password_reset'),
    path('reset-password/', views.reset_password_view, name='reset_password'),
    path('logout/', views.logout_view, name='logout'),

    # 2. Farmer Routes
    path('farmer/', views.farmer_dashboard, name='farmer_dashboard'),
    path('farmer/submit-query/', views.submit_query, name='submit_query'),
    path('farmer/queries/', views.my_queries, name='my_queries'),
    path('farmer/query/<str:pk>/', views.query_detail, name='query_detail'),
    path('farmer/query/<str:pk>/feedback/', views.query_detail, name='query_feedback'),
    path('farmer/my-farm/', views.my_farm_view, name='my_farm'),
    path('farmer/crop-guide/', views.crop_guide_view, name='crop_guide'),

    # 3. Agronomist Routes & Dedicated Pages
    path('agronomist/', views.agronomist_dashboard, name='agronomist_dashboard'),
    path('agronomist/ai-assistance/', views.agronomist_ai_assistance, name='agronomist_ai_assistance'),
    path('agronomist/new-queries/', views.agronomist_new_queries, name='agronomist_new_queries'),
    path('agronomist/assigned/', views.agronomist_assigned_queries, name='agronomist_assigned_queries'),
    path('agronomist/awaiting-info/', views.agronomist_awaiting_info, name='agronomist_awaiting_info'),
    path('agronomist/resolved/', views.agronomist_resolved_queries, name='agronomist_resolved_queries'),
    path('agronomist/review/<str:pk>/', views.agronomist_query_review, name='query_review'),
    path('agronomist/query-review/<str:pk>/', views.agronomist_query_review, name='agronomist_query_review'),

    # 4. Administrator Routes
    path('admin-portal/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-portal/verify/', views.admin_verify_agronomists, name='admin_verify_agronomists'),
    path('admin-portal/reassign/', views.admin_reassign_query, name='admin_reassign_query'),
    path('admin-portal/knowledge/', views.admin_knowledge_base, name='admin_knowledge_base'),

    # 5. Shared Pages
    path('profile/', views.profile_view, name='profile'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/mark-read/<int:notif_id>/', views.mark_notification_read, name='mark_notification_read'),
    path('support/', views.support_view, name='support'),

    # 6. Progressive Web App (PWA) Roots & SEO
    path('sw.js', views.service_worker_view, name='service_worker'),
    path('manifest.json', views.manifest_view, name='manifest'),
    path('offline/', views.offline_view, name='offline'),
    path('robots.txt', views.robots_txt_view, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml_view, name='sitemap_xml'),

    # 7. Demonstration Video Player
    path('demo-video/', views.demo_video_view, name='demo_video'),

    # 8. Live In-App Notification Polling APIs
    path('api/notifications/poll/', views.api_poll_notifications, name='api_poll_notifications'),
    path('api/notifications/mark-read/<int:notif_id>/', views.api_mark_notification_read, name='api_mark_notification_read'),
]

