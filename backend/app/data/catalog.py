"""Seed catalogue: services, FAQs, resources, blog, packages, testimonials, careers."""
from __future__ import annotations

SERVICES = [
    ("depression", "Depression Care", "brain", "mood",
     "Compassionate, evidence-based support for depression and low mood."),
    ("anxiety", "Anxiety Treatment", "wind", "anxiety",
     "Practical therapy to reduce worry, panic, and chronic tension."),
    ("ptsd", "PTSD & Trauma Recovery", "shield", "trauma",
     "Trauma-informed care to help you process and heal safely."),
    ("trauma", "Trauma Therapy", "heart-pulse", "trauma",
     "Specialist support for complex and acute trauma."),
    ("bipolar-disorder", "Bipolar Disorder Support", "activity", "mood",
     "Stabilization and long-term management of mood cycles."),
    ("adhd", "ADHD Assessment & Support", "zap", "neurodevelopmental",
     "Understanding attention, focus, and executive function."),
    ("ocd", "OCD Treatment", "repeat", "anxiety",
     "Evidence-based approaches for intrusive thoughts and compulsions."),
    ("schizophrenia", "Schizophrenia Care", "layers", "psychosis",
     "Coordinated, respectful care and medication management."),
    ("eating-disorders", "Eating Disorder Support", "utensils", "behavioral",
     "Recovery-focused, multidisciplinary eating disorder care."),
    ("addiction", "Addiction & Recovery", "anchor", "behavioral",
     "Confidential support for substance and behavioral addictions."),
    ("grief", "Grief Counseling", "cloud-rain", "life",
     "Space to process loss at your own pace."),
    ("marriage-counseling", "Marriage Counseling", "users", "relationships",
     "Rebuild connection, trust, and communication together."),
    ("family-therapy", "Family Therapy", "home", "relationships",
     "Strengthen family relationships and resolve conflict."),
    ("child-therapy", "Child Therapy", "smile", "youth",
     "Play-based, developmentally appropriate support for children."),
    ("teen-counseling", "Teen Counseling", "headphones", "youth",
     "Relatable support for adolescents navigating change."),
    ("workplace-wellness", "Workplace Wellness", "briefcase", "workplace",
     "Programs that support employee mental health at scale."),
    ("sleep-disorders", "Sleep Disorder Support", "moon", "sleep",
     "Improve sleep quality with evidence-based strategies."),
    ("stress-management", "Stress Management", "gauge", "stress",
     "Tools and therapy to manage pressure and prevent burnout."),
    ("anger-management", "Anger Management", "flame", "behavioral",
     "Understand triggers and build healthier responses."),
    ("crisis-intervention", "Crisis Intervention", "life-buoy", "crisis",
     "Immediate, stabilizing support during acute distress."),
    ("medication-management", "Medication Management", "pill", "medical",
     "Psychiatric evaluation and ongoing medication oversight."),
]

FAQS = [
    ("What is Harrison Mental Institution?",
     "We are a digital-first mental health services platform offering screening, therapy, "
     "psychiatry, and educational resources delivered by licensed professionals.", "general"),
    ("Do your assessments diagnose mental illness?",
     "No. All assessments are educational screening tools and are not a medical diagnosis. "
     "Results are reviewed by a licensed professional and released to you afterwards. Please "
     "consult a licensed mental health professional for diagnosis and treatment.", "assessments"),
    ("How does the assessment review process work?",
     "After you complete an assessment, our system calculates preliminary indicators privately. "
     "A licensed reviewer then reviews your submission and releases a report to your dashboard, "
     "along with an email notification.", "assessments"),
    ("What appointment types do you offer?",
     "In-person visits, secure online video sessions, and home visits where available.", "appointments"),
    ("Do you accept insurance?",
     "We support insurance claims for eligible plans as well as card payments via Stripe, "
     "Paystack, and Flutterwave.", "billing"),
    ("Are my conversations confidential?",
     "Yes. Messaging is encrypted, access is controlled by strict role-based permissions, and "
     "we follow healthcare-grade security and data-retention practices.", "privacy"),
    ("What are your office hours?",
     "Monday to Friday 8am-8pm and Saturday 9am-4pm (local time). Crisis resources are available "
     "any time on our Emergency Help page.", "general"),
    ("How do I book an appointment?",
     "Create an account, browse Meet Our Specialists, choose a therapist, and select an available "
     "time slot. Our AI assistant can also guide you through booking.", "appointments"),
]

RESOURCES = [
    ("understanding-anxiety", "Understanding Anxiety: A Practical Guide", "guide",
     "A calm, practical overview of what anxiety is and evidence-based ways to manage it."),
    ("sleep-hygiene-basics", "Sleep Hygiene Basics", "article",
     "Simple, science-backed habits to improve your sleep quality tonight."),
    ("grounding-techniques", "5 Grounding Techniques for Overwhelm", "infographic",
     "Quick techniques to reconnect with the present moment during distress."),
    ("supporting-a-loved-one", "How to Support a Loved One", "article",
     "Compassionate ways to be there for someone who is struggling."),
    ("mindful-breathing", "Mindful Breathing Practice", "video",
     "A guided breathing exercise to calm your nervous system."),
    ("burnout-recovery", "Recovering from Burnout", "podcast",
     "A conversation on recognizing burnout and rebuilding energy."),
]

BLOG_CATEGORIES = [
    ("wellbeing", "Wellbeing"),
    ("therapy", "Therapy & Treatment"),
    ("research", "Research & Insights"),
    ("self-care", "Self-Care"),
]

BLOG_POSTS = [
    ("five-small-habits-for-better-mental-health",
     "Five Small Habits for Better Mental Health", "wellbeing",
     "Tiny, sustainable habits often make the biggest difference to how we feel day to day.",
     "Mental health isn't built in grand gestures — it's built in small, repeatable habits. "
     "In this article we explore five evidence-informed practices: consistent sleep, daily "
     "movement, mindful pauses, meaningful connection, and gratitude. Each is simple to start "
     "and compounds over time.\n\nStart with one. Attach it to something you already do. "
     "Consistency beats intensity."),
    ("what-to-expect-from-your-first-therapy-session",
     "What to Expect From Your First Therapy Session", "therapy",
     "Starting therapy can feel daunting. Here's a friendly walkthrough of what usually happens.",
     "Your first session is mostly about getting to know each other. Your therapist will ask "
     "about what brought you in, your history, and your goals. There are no wrong answers, and "
     "you set the pace.\n\nRemember: screening tools you may complete are educational and not a "
     "diagnosis. Your therapist uses the full picture to support you."),
    ("understanding-the-stress-response",
     "Understanding the Stress Response", "research",
     "Why your body reacts the way it does under pressure — and what helps.",
     "The stress response is a survival mechanism. When it fires too often, it takes a toll. "
     "This article breaks down the science of the fight-or-flight response and shares practical, "
     "research-backed ways to regulate it, from breathing techniques to boundary-setting."),
]

PACKAGES = [
    ("starter-4", "Starter Package", 4, 360.0,
     ["4 therapy sessions", "Secure messaging", "Session summaries"]),
    ("focus-8", "Focus Package", 8, 680.0,
     ["8 therapy sessions", "Priority scheduling", "Treatment plan", "Secure messaging"]),
    ("comprehensive-12", "Comprehensive Package", 12, 960.0,
     ["12 therapy sessions", "Dedicated therapist", "Treatment plan", "Progress reports",
      "Priority support"]),
]

TESTIMONIALS = [
    ("Amara O.", "Patient", "The assessment review process made me feel genuinely cared for. "
     "Knowing a real professional looked at my results before I saw them meant a lot.", 5),
    ("James J.", "Patient", "Booking online therapy was seamless and my therapist is wonderful. "
     "The platform feels calm and trustworthy.", 5),
    ("Dr. Lena P.", "Therapist", "The clinical tools and review dashboard make managing my "
     "caseload efficient without losing the personal touch.", 5),
    ("Marcus T.", "Patient", "The resources and mood tracker help me stay on top of my wellbeing "
     "between sessions.", 4),
]

CAREERS = [
    ("licensed-therapist", "Licensed Therapist", "Clinical", "Remote / Hybrid", "Full-time",
     "Join our clinical team to deliver compassionate, evidence-based therapy.",
     ["Active license to practice", "2+ years clinical experience", "Telehealth comfortable"]),
    ("psychiatrist", "Consultant Psychiatrist", "Medical", "Hybrid", "Full-time",
     "Provide psychiatric evaluation and medication management within a multidisciplinary team.",
     ["Board-certified psychiatrist", "Prescribing authority", "Collaborative mindset"]),
    ("client-support-specialist", "Client Support Specialist", "Operations", "Remote", "Full-time",
     "Be the welcoming first point of contact for people seeking support.",
     ["Excellent communication", "Empathy and patience", "Customer support experience"]),
]
