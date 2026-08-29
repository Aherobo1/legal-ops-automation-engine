import datetime
import holidays
from dateutil.relativedelta import relativedelta

# Load Georgia state holidays
ga_holidays = holidays.US(subdiv='GA')

def apply_g2(date_obj: datetime.date) -> datetime.date:
    """
    Rule G-2: Weekend/Holiday Roll
    While date is Saturday (5) or Sunday (6) or a Georgia legal holiday,
    roll to the next business day.
    """
    while date_obj.weekday() >= 5 or date_obj in ga_holidays:
        date_obj += datetime.timedelta(days=1)
    return date_obj


def calculate_chain_1_complaint(service_date_str, served_with_interrogatories, service_method):
    """
    CHAIN 1: Complaint -> Answer -> Default -> Default Judgment
    service_method: "HAND", "MAIL", "EMAIL" (Note: G-3 +3 days does NOT apply to original service)
    """
    service_date = datetime.datetime.strptime(service_date_str, "%Y-%m-%d").date()
    events = []
    
    # Base Answer Deadline
    if served_with_interrogatories:
        answer_deadline = apply_g2(service_date + datetime.timedelta(days=45))
    else:
        answer_deadline = apply_g2(service_date + datetime.timedelta(days=30))
        
    events.append({
        "label": "Answer Due",
        "date": answer_deadline.strftime("%Y-%m-%d"),
        "priority": "HIGH",
        "hard_deadline": False,
        "notes": ""
    })
    
    events.append({
        "label": "Reminder: Answer deadline in 7 days",
        "date": (answer_deadline - datetime.timedelta(days=7)).strftime("%Y-%m-%d"),
        "priority": "LOW",
        "hard_deadline": False,
        "notes": ""
    })

    events.append({
        "label": "Reminder: Answer deadline in 3 days - URGENT",
        "date": (answer_deadline - datetime.timedelta(days=3)).strftime("%Y-%m-%d"),
        "priority": "HIGH",
        "hard_deadline": False,
        "notes": ""
    })
    
    # Auto default if no answer
    default_date = answer_deadline + datetime.timedelta(days=1)
    events.append({
        "label": "Auto-Default if No Answer",
        "date": default_date.strftime("%Y-%m-%d"),
        "priority": "CRITICAL",
        "hard_deadline": False,
        "condition": "answer_status != FILED",
        "notes": ""
    })

    # Right to Open Default Expires
    open_default_window_end = apply_g2(default_date + datetime.timedelta(days=15))
    events.append({
        "label": "Right-to-Open Default Expires",
        "date": open_default_window_end.strftime("%Y-%m-%d"),
        "priority": "HIGH",
        "hard_deadline": False,
        "condition": "answer_status != FILED",
        "notes": "Defendant can open default as of right during the 15 days window."
    })
    
    # Irretrievable Default
    irretrievable_default = open_default_window_end + datetime.timedelta(days=1)
    events.append({
        "label": "Irretrievable Default - File for Default Judgment",
        "date": irretrievable_default.strftime("%Y-%m-%d"),
        "priority": "CRITICAL",
        "hard_deadline": False,
        "condition": "answer_status != FILED",
        "notes": ""
    })
    
    return events


def calculate_chain_2_motions(motion_service_date_str, service_method, motion_type, hearing_date_str=None, filed_with_or_before_answer=False):
    """
    CHAIN 2: Motions Practice - Filing & Responses
    service_method: "HAND", "MAIL", "EMAIL"
    motion_type: "GENERAL", "MOTION_TO_DISMISS", "MORE_DEFINITE_STATEMENT", "MOTION_TO_STRIKE"
    """
    motion_service_date = datetime.datetime.strptime(motion_service_date_str, "%Y-%m-%d").date()
    events = []
    
    base_response_days = 30
    if service_method in ["MAIL", "EMAIL"]:
        base_response_days += 3
        
    response_deadline = apply_g2(motion_service_date + datetime.timedelta(days=base_response_days))
    
    events.append({
        "label": "Response to Motion Due",
        "date": response_deadline.strftime("%Y-%m-%d"),
        "priority": "HIGH",
        "hard_deadline": False,
        "notes": ""
    })

    events.append({
        "label": "Reminder: Motion response due in 7 days",
        "date": (response_deadline - datetime.timedelta(days=7)).strftime("%Y-%m-%d"),
        "priority": "LOW",
        "hard_deadline": False,
        "notes": ""
    })
    
    events.append({
        "label": "E-File Notification Due",
        "date": (motion_service_date + datetime.timedelta(days=1)).strftime("%Y-%m-%d"),
        "priority": "LOW",
        "hard_deadline": False,
        "notes": ""
    })

    if hearing_date_str:
        hearing_date = datetime.datetime.strptime(hearing_date_str, "%Y-%m-%d").date()
        service_cutoff = hearing_date - datetime.timedelta(days=5)
        events.append({
            "label": "Motion Must Be Served By (if not yet)",
            "date": service_cutoff.strftime("%Y-%m-%d"),
            "priority": "HIGH",
            "hard_deadline": False,
            "notes": ""
        })

    if motion_type == "MOTION_TO_DISMISS" and filed_with_or_before_answer:
        events.append({
            "label": "Discovery Stay Ends (90-day max)",
            "date": (motion_service_date + datetime.timedelta(days=90)).strftime("%Y-%m-%d"),
            "priority": "HIGH",
            "hard_deadline": False,
            "notes": "Discovery is AUTOMATICALLY STAYED for 90 days from filing of MTD, OR until court rules on MTD."
        })

    return events


def calculate_chain_3_summary_judgment(msj_service_date_str, service_method, hearing_date_str=None):
    msj_service_date = datetime.datetime.strptime(msj_service_date_str, "%Y-%m-%d").date()
    events = []
    
    base_response_days = 30
    if service_method in ["MAIL", "EMAIL"]:
        base_response_days += 3
        
    response_deadline = apply_g2(msj_service_date + datetime.timedelta(days=base_response_days))
    
    events.append({
        "label": "Opposition to MSJ Due",
        "date": response_deadline.strftime("%Y-%m-%d"),
        "priority": "CRITICAL",
        "hard_deadline": False,
        "notes": ""
    })

    events.append({
        "label": "Reminder: MSJ response due in 14 days",
        "date": (response_deadline - datetime.timedelta(days=14)).strftime("%Y-%m-%d"),
        "priority": "LOW",
        "hard_deadline": False,
        "notes": ""
    })

    events.append({
        "label": "Reminder: MSJ response due in 7 days - URGENT",
        "date": (response_deadline - datetime.timedelta(days=7)).strftime("%Y-%m-%d"),
        "priority": "HIGH",
        "hard_deadline": False,
        "notes": ""
    })

    oral_hearing_deadline = apply_g2(response_deadline + datetime.timedelta(days=5))
    events.append({
        "label": "Request for Oral Hearing Due",
        "date": oral_hearing_deadline.strftime("%Y-%m-%d"),
        "priority": "HIGH",
        "hard_deadline": False,
        "notes": ""
    })

    if hearing_date_str:
        hearing_date = datetime.datetime.strptime(hearing_date_str, "%Y-%m-%d").date()
        if hearing_date < (msj_service_date + datetime.timedelta(days=30)):
            events.append({
                "label": "WARNING: Hearing date may violate 30-day service rule",
                "date": hearing_date.strftime("%Y-%m-%d"),
                "priority": "CRITICAL",
                "hard_deadline": False,
                "notes": "Attorney review needed."
            })
            
    return events


def calculate_chain_3b_post_judgment(judgment_date_str, was_jury_trial=False):
    judgment_date = datetime.datetime.strptime(judgment_date_str, "%Y-%m-%d").date()
    events = []
    
    reconsider_deadline = apply_g2(judgment_date + datetime.timedelta(days=30))
    events.append({
        "label": "Motion to Alter/Amend Judgment Due",
        "date": reconsider_deadline.strftime("%Y-%m-%d"),
        "priority": "HIGH",
        "hard_deadline": False,
        "notes": ""
    })

    appeal_deadline = apply_g2(judgment_date + datetime.timedelta(days=30))
    events.append({
        "label": "Notice of Appeal Due",
        "date": appeal_deadline.strftime("%Y-%m-%d"),
        "priority": "CRITICAL",
        "hard_deadline": True,
        "notes": "HARD DEADLINE - NO EXTENSIONS PERMITTED"
    })

    events.append({
        "label": "Reminder: APPEAL DEADLINE in 14 days (NOT EXTENDABLE)",
        "date": (appeal_deadline - datetime.timedelta(days=14)).strftime("%Y-%m-%d"),
        "priority": "CRITICAL",
        "hard_deadline": False,
        "notes": ""
    })
    events.append({
        "label": "Reminder: APPEAL DEADLINE in 7 days (NOT EXTENDABLE)",
        "date": (appeal_deadline - datetime.timedelta(days=7)).strftime("%Y-%m-%d"),
        "priority": "CRITICAL",
        "hard_deadline": False,
        "notes": ""
    })

    if was_jury_trial:
        jnov_deadline = apply_g2(judgment_date + datetime.timedelta(days=30))
        events.append({
            "label": "JNOV Motion Due",
            "date": jnov_deadline.strftime("%Y-%m-%d"),
            "priority": "CRITICAL",
            "hard_deadline": True,
            "notes": "HARD DEADLINE - NO EXTENSIONS PERMITTED"
        })

        new_trial_deadline = apply_g2(judgment_date + datetime.timedelta(days=30))
        events.append({
            "label": "Motion for New Trial Due",
            "date": new_trial_deadline.strftime("%Y-%m-%d"),
            "priority": "CRITICAL",
            "hard_deadline": True,
            "notes": "HARD DEADLINE - NO EXTENSIONS PERMITTED"
        })
        
    return events


def calculate_chain_4_discovery(discovery_service_date_str, service_method, discovery_type, direction, complaint_service_date_str=None, answer_date_str=None):
    """
    discovery_type: "INTERROGATORIES", "REQUESTS_FOR_PRODUCTION", "REQUESTS_FOR_ADMISSION"
    direction: "RECEIVED", "SENT"
    complaint_service_date_str: provided if served with complaint (starts from complaint service date, 45 days)
    answer_date_str: provided if tracking the 6-month discovery window
    """
    events = []
    
    if answer_date_str:
        answer_date = datetime.datetime.strptime(answer_date_str, "%Y-%m-%d").date()
        discovery_deadline = apply_g2(answer_date + relativedelta(months=6))
        
        events.append({
            "label": "Discovery Completion Deadline",
            "date": discovery_deadline.strftime("%Y-%m-%d"),
            "priority": "HIGH",
            "hard_deadline": False,
            "notes": ""
        })
        events.append({
            "label": "Reminder: Discovery closes in 60 days",
            "date": (discovery_deadline - datetime.timedelta(days=60)).strftime("%Y-%m-%d"),
            "priority": "LOW",
            "hard_deadline": False,
            "notes": ""
        })
        events.append({
            "label": "Reminder: Discovery closes in 30 days - URGENT",
            "date": (discovery_deadline - datetime.timedelta(days=30)).strftime("%Y-%m-%d"),
            "priority": "HIGH",
            "hard_deadline": False,
            "notes": ""
        })

    if discovery_service_date_str:
        disc_service_date = datetime.datetime.strptime(discovery_service_date_str, "%Y-%m-%d").date()
        
        served_with_complaint = (complaint_service_date_str is not None)
        
        if served_with_complaint:
            base_period = 45
            start_date = datetime.datetime.strptime(complaint_service_date_str, "%Y-%m-%d").date()
        else:
            base_period = 30
            start_date = disc_service_date
            
        if service_method in ["MAIL", "EMAIL"]:
            base_period += 3
            
        response_deadline = apply_g2(start_date + datetime.timedelta(days=base_period))
        
        if discovery_type == "INTERROGATORIES":
            label_prefix = "OUR Interrogatory Responses Due" if direction == "RECEIVED" else "Opposing Interrogatory Responses Due"
            events.append({
                "label": label_prefix,
                "date": response_deadline.strftime("%Y-%m-%d"),
                "priority": "HIGH",
                "hard_deadline": False,
                "notes": ""
            })
            
        elif discovery_type == "REQUESTS_FOR_PRODUCTION":
            label_prefix = "OUR RFP Responses Due" if direction == "RECEIVED" else "Opposing RFP Responses Due"
            events.append({
                "label": label_prefix,
                "date": response_deadline.strftime("%Y-%m-%d"),
                "priority": "HIGH",
                "hard_deadline": False,
                "notes": ""
            })
            
        elif discovery_type == "REQUESTS_FOR_ADMISSION":
            if direction == "RECEIVED":
                events.append({
                    "label": "OUR RFA Responses Due - FAILURE = DEEMED ADMITTED",
                    "date": response_deadline.strftime("%Y-%m-%d"),
                    "priority": "CRITICAL",
                    "hard_deadline": False,
                    "notes": ""
                })
                events.append({
                    "label": "Reminder: RFA response due in 21 days",
                    "date": (response_deadline - datetime.timedelta(days=21)).strftime("%Y-%m-%d"),
                    "priority": "LOW",
                    "hard_deadline": False,
                    "notes": ""
                })
                events.append({
                    "label": "Reminder: RFA response due in 14 days",
                    "date": (response_deadline - datetime.timedelta(days=14)).strftime("%Y-%m-%d"),
                    "priority": "LOW",
                    "hard_deadline": False,
                    "notes": ""
                })
                events.append({
                    "label": "Reminder: RFA response in 7 days - DEEMED ADMITTED IF MISSED",
                    "date": (response_deadline - datetime.timedelta(days=7)).strftime("%Y-%m-%d"),
                    "priority": "CRITICAL",
                    "hard_deadline": False,
                    "notes": ""
                })
                events.append({
                    "label": "Reminder: RFA response in 3 days - CRITICAL",
                    "date": (response_deadline - datetime.timedelta(days=3)).strftime("%Y-%m-%d"),
                    "priority": "CRITICAL",
                    "hard_deadline": False,
                    "notes": ""
                })
            else:
                events.append({
                    "label": "Opposing RFA Responses Due",
                    "date": response_deadline.strftime("%Y-%m-%d"),
                    "priority": "HIGH",
                    "hard_deadline": False,
                    "notes": ""
                })
                events.append({
                    "label": "Check: RFA Matters Deemed Admitted?",
                    "date": (response_deadline + datetime.timedelta(days=1)).strftime("%Y-%m-%d"),
                    "priority": "HIGH",
                    "hard_deadline": False,
                    "notes": "If no response received, matters are ADMITTED by operation of law"
                })

    return events

# Main engine dispatcher
def calculate_deadlines(payload):
    events = []
    chain_type = payload.get("chain_type")
    
    if chain_type == "COMPLAINT":
        events = calculate_chain_1_complaint(
            service_date_str=payload.get("service_date"),
            served_with_interrogatories=payload.get("served_with_interrogatories", False),
            service_method=payload.get("service_method", "HAND")
        )
    elif chain_type == "MOTIONS":
        events = calculate_chain_2_motions(
            motion_service_date_str=payload.get("motion_service_date"),
            service_method=payload.get("service_method", "HAND"),
            motion_type=payload.get("motion_type", "GENERAL"),
            hearing_date_str=payload.get("hearing_date"),
            filed_with_or_before_answer=payload.get("filed_with_or_before_answer", False)
        )
    elif chain_type == "SUMMARY_JUDGEMENT":
        events = calculate_chain_3_summary_judgment(
            msj_service_date_str=payload.get("msj_service_date"),
            service_method=payload.get("service_method", "HAND"),
            hearing_date_str=payload.get("hearing_date")
        )
    elif chain_type == "POST_JUDGEMENT":
        events = calculate_chain_3b_post_judgment(
            judgment_date_str=payload.get("judgment_date"),
            was_jury_trial=payload.get("was_jury_trial", False)
        )
    elif chain_type == "DISCOVERY":
        events = calculate_chain_4_discovery(
            discovery_service_date_str=payload.get("discovery_service_date"),
            service_method=payload.get("service_method", "HAND"),
            discovery_type=payload.get("discovery_type"),
            direction=payload.get("direction", "RECEIVED"),
            complaint_service_date_str=payload.get("complaint_service_date"),
            answer_date_str=payload.get("answer_date")
        )
    else:
        raise ValueError(f"Unknown chain_type: {chain_type}")
        
    return {"calculated_events": events}
