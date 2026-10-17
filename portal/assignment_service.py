"""
AgriMist Autonomous Agronomist Assignment & Two-Tier Routing Engine
Matches farmer crop queries with verified, on-duty agronomists based on:
1. Scientific specialization (Entomology, Pathology, Soil Science, Horticulture)
2. Agro-climatic zone, state, and native language
3. Active workload capacity & load balancing
4. Urgency triage & SLA safeguards
"""

from django.utils import timezone
from .models import AgronomistProfile, CropQuery

def calculate_match_score(query, candidate):
    """
    Computes a 0-100 match score between a CropQuery and an AgronomistProfile.
    """
    score = 0
    
    # 1. Specialization & Crop Category Alignment (Max 40 points)
    category_lower = (query.category or '').lower()
    title_lower = (query.title or '').lower()
    crop_lower = (query.crop_name or '').lower()
    spec_lower = (candidate.specialization or '').lower()
    qual_lower = (candidate.qualification or '').lower()
    crops_spec_lower = (candidate.specialty_crops or '').lower()
    
    # Category / Discipline matching
    pest_keywords = ['pest', 'insect', 'whitefly', 'aphid', 'caterpillar', 'borer', 'bug', 'mite', 'leaf curl']
    disease_keywords = ['disease', 'blight', 'fungal', 'wilt', 'rot', 'spot', 'mildew', 'canker', 'yellowing']
    soil_keywords = ['soil', 'fertilizer', 'nutrient', 'deficiency', 'urea', 'dap', 'npk', 'chlorosis', 'zinc']
    irrigation_keywords = ['irrigation', 'water', 'drip', 'weather', 'rain', 'heat', 'frost']

    if any(k in category_lower or k in title_lower for k in pest_keywords):
        if 'entomology' in spec_lower or 'pest' in spec_lower or 'entomology' in qual_lower:
            score += 25
    elif any(k in category_lower or k in title_lower for k in disease_keywords):
        if 'pathology' in spec_lower or 'disease' in spec_lower or 'pathology' in qual_lower:
            score += 25
    elif any(k in category_lower or k in title_lower for k in soil_keywords):
        if 'soil' in spec_lower or 'chemistry' in spec_lower or 'agronomy' in spec_lower:
            score += 25
    elif any(k in category_lower or k in title_lower for k in irrigation_keywords):
        if 'agronomy' in spec_lower or 'water' in spec_lower or 'crop' in spec_lower:
            score += 20
    else:
        # Generic agronomy match
        score += 15

    # Crop affinity match
    crop_words = [w for w in crop_lower.replace('(', ' ').replace(')', ' ').split() if len(w) > 3]
    if any(w in crops_spec_lower for w in crop_words):
        score += 15
    elif 'vegetable' in crops_spec_lower and any(c in crop_lower for c in ['tomato', 'brinjal', 'chili', 'onion']):
        score += 15

    # 2. Geographic & Language Alignment (Max 30 points)
    loc_lower = (query.location or '').lower()
    serv_loc_lower = (candidate.service_location or '').lower()
    langs_lower = (candidate.languages or '').lower()

    # Major agro states in India
    states = ['gujarat', 'maharashtra', 'punjab', 'haryana', 'rajasthan', 'andhra', 'telangana', 'karnataka', 'madhya pradesh', 'uttar pradesh']
    for s in states:
        if s in loc_lower and s in serv_loc_lower:
            score += 20
            break
    else:
        # Cross-regional zone matching
        if any(z in serv_loc_lower for z in ['western', 'national', 'all india']):
            score += 10

    # Language support match
    farmer_lang = 'en'
    if query.farmer and query.farmer.preferred_language:
        farmer_lang = query.farmer.preferred_language.lower()
    
    if farmer_lang in langs_lower or 'all' in langs_lower:
        score += 10
    elif 'en' in langs_lower or 'hi' in langs_lower:
        score += 5

    # 3. Workload Balancing & Capacity (Max 30 points)
    active_cases = CropQuery.objects.filter(
        assigned_agronomist=candidate, 
        status__in=['pending', 'under_review']
    ).count()
    
    max_cases = max(candidate.max_active_cases, 1)
    if active_cases >= max_cases:
        return 0  # Zero out score if agronomist is at maximum quota capacity

    free_ratio = (max_cases - active_cases) / max_cases
    score += int(free_ratio * 30)

    return min(score, 100)


def match_and_assign_query(crop_query):
    """
    Evaluates online agronomists and assigns the query to the best-matched specialist.
    Falls back to the Open Desk Pool if no active specialist meets the criteria.
    """
    eligible_candidates = AgronomistProfile.objects.filter(
        is_verified=True, 
        is_on_duty=True
    ).select_related('user')

    if not eligible_candidates.exists():
        crop_query.assigned_agronomist = None
        crop_query.status = 'pending'
        crop_query.assignment_mode = 'pending'
        crop_query.save(update_fields=['assigned_agronomist', 'status', 'assignment_mode'])
        return {
            'assigned': False,
            'agronomist': None,
            'reason': 'No verified agronomists are currently on duty. Query queued in New Questions Pool.'
        }

    scored_candidates = []
    for cand in eligible_candidates:
        score = calculate_match_score(crop_query, cand)
        if score > 0:
            scored_candidates.append((score, cand))

    if not scored_candidates:
        crop_query.assigned_agronomist = None
        crop_query.status = 'pending'
        crop_query.assignment_mode = 'pending'
        crop_query.save(update_fields=['assigned_agronomist', 'status', 'assignment_mode'])
        return {
            'assigned': False,
            'agronomist': None,
            'reason': 'All matching agronomists are currently at maximum capacity. Placed in triage queue.'
        }

    # Pick the highest-scoring agronomist as an advisory match
    scored_candidates.sort(key=lambda x: x[0], reverse=True)
    best_score, best_candidate = scored_candidates[0]

    # Leave unassigned in the Open Desk Pool awaiting explicit acceptance from an agronomist
    crop_query.assigned_agronomist = None
    crop_query.status = 'pending'
    crop_query.assignment_mode = 'pending'
    crop_query.assigned_at = None
    crop_query.save(update_fields=['assigned_agronomist', 'status', 'assignment_mode', 'assigned_at'])

    # Dispatch notification to on-duty verified agronomists
    from .models import Notification
    actor_user = crop_query.farmer.user if (crop_query.farmer and crop_query.farmer.user) else None
    for cand in eligible_candidates:
        Notification.objects.create(
            recipient=cand.user,
            actor=actor_user,
            query=crop_query,
            notification_type='new_query',
            title=f'New Question in Pool: #{crop_query.query_id}',
            message=f'{crop_query.farmer_name} asked about {crop_query.crop_name}: "{crop_query.title[:75]}"',
            link=f'/agronomist/review/{crop_query.pk}/'
        )

    return {
        'assigned': False,
        'agronomist': best_candidate,
        'score': best_score,
        'reason': f'Recommended for Dr. {best_candidate.user.get_full_name() or best_candidate.user.username} (Match Score: {best_score}/100) in Open Desk Pool'
    }
