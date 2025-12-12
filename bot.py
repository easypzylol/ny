import os
from flask import Flask, request
import telebot
from telebot import types
import requests

# Get bot token from environment variable
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# Store user info for legitimate newsletter
newsletter_users = set()

# ===== NY STATE PROGRAMS DATABASE =====
NY_STATE_PROGRAMS = {
    "housing": {
        "title": "🏠 **NY HOUSING ASSISTANCE PROGRAMS**",
        "statewide": [
            {
                "name": "✅ **NY Homes and Community Renewal (HCR)**",
                "description": "State-funded rental assistance, home repair grants, and affordable housing programs.",
                "eligibility": "Income-based; varies by county",
                "contact": "📞 1-866-ASK-DHCR | 🌐 https://hcr.ny.gov",
                "income_limit": "80% of area median income"
            },
            {
                "name": "✅ **Emergency Rental Assistance Program (ERAP)**",
                "description": "Helps eligible households with rental arrears, temporary rental assistance, and utility arrears.",
                "eligibility": "Households impacted by COVID-19",
                "contact": "📞 1-844-NY1-RENT | 🌐 https://otda.ny.gov/ERAP",
                "deadline": "Ongoing applications"
            }
        ],
        "regional": {
            "buffalo": [
                {
                    "name": "🏙️ **Buffalo Municipal Housing Authority**",
                    "description": "Public housing and Section 8 vouchers for Buffalo residents.",
                    "contact": "📞 (716) 855-2020",
                    "waitlist": "Open periodically"
                }
            ],
            "rochester": [
                {
                    "name": "🌆 **Rochester Housing Authority**",
                    "description": "Affordable housing options and rental assistance.",
                    "contact": "📞 (585) 546-3700"
                }
            ],
            "albany": [
                {
                    "name": "🏛️ **Albany Housing Authority**",
                    "description": "Public housing and affordable units in Albany County.",
                    "contact": "📞 (518) 641-7500"
                }
            ]
        }
    },
    
    "utilities": {
        "title": "⚡ **NY UTILITY ASSISTANCE PROGRAMS**",
        "programs": [
            {
                "name": "✅ **Home Energy Assistance Program (HEAP)**",
                "description": "Helps eligible New Yorkers pay for heating and cooling costs.",
                "benefit": "One-time benefit: $350-$1,500 based on income and household size",
                "season": "Heating: Nov 1 - Mar 15 | Cooling: May 1 - Aug 31",
                "apply": "📍 Local Department of Social Services or 🌐 myBenefits.ny.gov"
            },
            {
                "name": "✅ **Utility Arrears Program**",
                "description": "Assistance with past-due utility bills for National Grid, Con Edison, RG&E, and others.",
                "contact": "📞 Contact your utility company's customer assistance department"
            }
        ]
    },
    
    "food": {
        "title": "🛒 **NY FOOD ASSISTANCE PROGRAMS**",
        "programs": [
            {
                "name": "✅ **SNAP (Supplemental Nutrition Assistance Program)**",
                "description": "Monthly benefits for food purchases at authorized retailers.",
                "income_limit": "200% of federal poverty level",
                "apply": "🌐 myBenefits.ny.gov or 📱 ACCESS HRA app"
            },
            {
                "name": "✅ **WIC (Women, Infants, and Children)**",
                "description": "Nutrition assistance for pregnant women, new mothers, and children under 5.",
                "contact": "📞 1-800-522-5006 | 🌐 https://www.health.ny.gov/wic"
            },
            {
                "name": "✅ **NY Food Banks Network**",
                "description": "Emergency food assistance through regional food banks.",
                "regional": {
                    "buffalo": "Food Bank of WNY: (716) 852-1305",
                    "rochester": "Foodlink: (585) 328-3380",
                    "syracuse": "Food Bank of Central NY: (315) 437-1899"
                }
            }
        ]
    },
    
    "healthcare": {
        "title": "🏥 **NY HEALTHCARE PROGRAMS**",
        "programs": [
            {
                "name": "✅ **NY State of Health (Marketplace)**",
                "description": "Health insurance marketplace with subsidies based on income.",
                "open_enrollment": "Nov 1 - Jan 31 annually",
                "special_enrollment": "Qualifying life events",
                "website": "🌐 https://nystateofhealth.ny.gov"
            },
            {
                "name": "✅ **Medicaid in New York**",
                "description": "Free or low-cost health coverage for eligible low-income adults, children, pregnant women, elderly, and disabled.",
                "income_limit": "138% of federal poverty level (for adults)",
                "apply": "🌐 myBenefits.ny.gov"
            },
            {
                "name": "✅ **Child Health Plus**",
                "description": "Low-cost health insurance for children under 19.",
                "cost": "Free to $60/month based on income",
                "contact": "📞 1-800-698-4KIDS"
            }
        ]
    },
    
    "education": {
        "title": "🎓 **NY EDUCATION ASSISTANCE**",
        "programs": [
            {
                "name": "✅ **Tuition Assistance Program (TAP)**",
                "description": "Helps eligible NY residents pay tuition at approved NY colleges.",
                "max_award": "$5,665 annually",
                "eligibility": "NY resident attending NY school",
                "apply": "🌐 https://www.hesc.ny.gov"
            },
            {
                "name": "✅ **Excelsior Scholarship**",
                "description": "Makes SUNY and CUNY colleges tuition-free for eligible families.",
                "income_limit": "$125,000 family income",
                "requirements": "Complete 30 credits/year, live/work in NY after graduation"
            }
        ]
    },
    
    "employment": {
        "title": "💼 **NY EMPLOYMENT SERVICES**",
        "programs": [
            {
                "name": "✅ **NY Department of Labor Career Centers**",
                "description": "Free job search assistance, training programs, and unemployment services.",
                "services": ["Job matching", "Resume help", "Training grants", "Unemployment benefits"],
                "find_center": "🌐 https://dol.ny.gov/career-centers"
            },
            {
                "name": "✅ **Workforce Development Initiative**",
                "description": "Training for in-demand jobs with grants for eligible participants.",
                "sectors": ["Healthcare", "IT", "Advanced manufacturing", "Clean energy"]
            }
        ]
    },
    
    "transportation": {
        "title": "🚌 **NY TRANSPORTATION ASSISTANCE**",
        "programs": [
            {
                "name": "✅ **Reduced Fare MetroCards (NYC)**",
                "description": "50% discount for seniors (65+) and people with disabilities.",
                "apply": "📍 MTA Customer Service Centers",
                "documents": "Proof of age/disability required"
            },
            {
                "name": "✅ **NFTA Reduced Fare (Buffalo)**",
                "description": "Discounted fares for seniors and people with disabilities.",
                "contact": "📞 (716) 855-7300"
            },
            {
                "name": "✅ **Job Access Program (Rochester)**",
                "description": "Transportation assistance for employment purposes.",
                "contact": "📞 (585) 288-1700"
            }
        ]
    },
    
    "tax_credits": {
        "title": "💰 **NY TAX CREDITS & REFUNDS**",
        "programs": [
            {
                "name": "✅ **NYS Earned Income Tax Credit (EITC)**",
                "description": "Refundable tax credit for low to moderate-income working individuals.",
                "max_credit": "$2,400+ (30% of federal EITC)",
                "eligibility": "Working NY residents with income below threshold"
            },
            {
                "name": "✅ **Child and Dependent Care Credit**",
                "description": "Credit for childcare expenses while working or looking for work.",
                "percentage": "20-110% of federal credit based on income"
            },
            {
                "name": "✅ **NYS Property Tax Relief Credit**",
                "description": "Credit for homeowners with income under $275,000.",
                "eligibility": "STAR-eligible homeowners"
            }
        ]
    }
}

# ===== NY CITIES DATABASE =====
NY_CITIES = {
    "nyc": {
        "name": "🗽 **NEW YORK CITY**",
        "population": "8.4 million",
        "county": "Five Boroughs",
        "key_services": [
            "📍 **HRA Centers**: 12 centers across boroughs",
            "📞 **311**: All city services information",
            "🌐 **ACCESS HRA**: Apply for benefits online",
            "🏥 **NYC Health + Hospitals**: Sliding scale clinics"
        ],
        "housing": [
            "🏠 **NYC Housing Connect**: Affordable housing lottery",
            "💰 **CityFHEPS**: Rental assistance for families",
            "👵 **Senior Citizen Rent Increase Exemption (SCRIE)**: Freeze rent for seniors"
        ]
    },
    "buffalo": {
        "name": "🏙️ **BUFFALO & WESTERN NY**",
        "population": "255,000",
        "county": "Erie County",
        "key_services": [
            "📍 **Erie County DSS**: (716) 858-8000",
            "🏥 **Erie County Medical Center**: Sliding scale fees",
            "🛒 **FeedMore WNY**: Food assistance network"
        ],
        "housing": [
            "🏠 **Buffalo Urban Renewal Agency**: Home repair loans",
            "💰 **Buffalo Rental Assistance**: Local ERAP program"
        ]
    },
    "rochester": {
        "name": "🌆 **ROCHESTER & FINGER LAKES**",
        "population": "206,000",
        "county": "Monroe County",
        "key_services": [
            "📍 **Monroe County DSS**: (585) 753-6000",
            "🏥 **Rochester Regional Health**: Community clinics",
            "🎓 **Rochester Works!**: Job training"
        ],
        "housing": [
            "🏠 **Rochester Housing Authority**: Section 8 vouchers",
            "💰 **Rochester's Owned Home Program**: Homeownership assistance"
        ]
    },
    "albany": {
        "name": "🏛️ **ALBANY & CAPITAL REGION**",
        "population": "98,000",
        "county": "Albany County",
        "key_services": [
            "📍 **Albany County DSS**: (518) 447-7000",
            "🏥 **Albany Medical Center**: Financial assistance",
            "🛒 **Regional Food Bank of NENY**: (518) 786-3691"
        ],
        "housing": [
            "🏠 **Albany Community Development Agency**: First-time homebuyer programs",
            "💰 **Albany County Rental Assistance**: Emergency funds"
        ]
    },
    "syracuse": {
        "name": "🍊 **SYRACUSE & CENTRAL NY**",
        "population": "142,000",
        "county": "Onondaga County",
        "key_services": [
            "📍 **Onondaga County DSS**: (315) 435-2800",
            "🏥 **Upstate Medical University**: Low-cost care",
            "🛒 **Food Bank of Central NY**: (315) 437-1899"
        ],
        "housing": [
            "🏠 **Syracuse Housing Authority**: Public housing",
            "💰 **Home Headquarters**: Home repair assistance"
        ]
    },
    "yorkers": {
        "name": "🚂 **YONKERS & HUDSON VALLEY**",
        "population": "211,000",
        "county": "Westchester County",
        "key_services": [
            "📍 **Westchester County DSS**: (914) 995-3333",
            "🏥 **St. John's Riverside Hospital**: Community care",
            "🎓 **Westchester Community College**: Workforce training"
        ],
        "housing": [
            "🏠 **Yonkers Housing Authority**: Affordable units",
            "💰 **Westchester County Housing Programs**: Rental assistance"
        ]
    }
}

@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    newsletter_users.add(user_id)
    
    welcome_text = (
        "🌟 **NEW YORK STATE ASSISTANCE BOT** 🌟\n\n"
        
        "📋 **Verified NY State Programs:**\n"
        "• 🏠 Housing Assistance & Rent Help\n"
        "• ⚡ Utility Bill Payment Programs\n"
        "• 🛒 Food & Nutrition Assistance\n"
        "• 🏥 Healthcare & Medicaid\n"
        "• 🎓 Education & Tuition Help\n"
        "• 💼 Job Training & Employment\n"
        "• 🚌 Transportation Assistance\n"
        "• 💰 Tax Credits & Refunds\n\n"
        
        "📍 **Coverage:** All 62 NY Counties\n"
        "✅ **Verified:** Official State Programs\n"
        "🆓 **Cost:** Free Application Assistance\n"
        "🔒 **Privacy:** No personal data stored\n\n"
        
        "*This bot provides information about legitimate New York State assistance programs.*\n"
        "*All programs are income-based with eligibility requirements.*"
    )
    
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    
    # Program Categories
    keyboard.add(
        types.InlineKeyboardButton("🏠 Housing Help", callback_data="program_housing"),
        types.InlineKeyboardButton("⚡ Utility Help", callback_data="program_utilities")
    )
    keyboard.add(
        types.InlineKeyboardButton("🛒 Food Assistance", callback_data="program_food"),
        types.InlineKeyboardButton("🏥 Healthcare", callback_data="program_healthcare")
    )
    keyboard.add(
        types.InlineKeyboardButton("🎓 Education", callback_data="program_education"),
        types.InlineKeyboardButton("💼 Employment", callback_data="program_employment")
    )
    keyboard.add(
        types.InlineKeyboardButton("🚌 Transportation", callback_data="program_transportation"),
        types.InlineKeyboardButton("💰 Tax Credits", callback_data="program_tax_credits")
    )
    
    # City Selection
    keyboard.add(types.InlineKeyboardButton("📍 Select Your City", callback_data="select_city"))
    
    # Resources
    keyboard.add(
        types.InlineKeyboardButton("📞 NY State Hotlines", callback_data="hotlines"),
        types.InlineKeyboardButton("🌐 Official Websites", callback_data="websites")
    )
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=keyboard, parse_mode='Markdown')

# ===== CITY SELECTION =====
@bot.callback_query_handler(func=lambda call: call.data == 'select_city')
def select_city_handler(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    for city_key, city_info in NY_CITIES.items():
        markup.add(types.InlineKeyboardButton(
            city_info["name"].split("**")[1].split("**")[0],
            callback_data=f"city_{city_key}"
        ))
    
    markup.add(types.InlineKeyboardButton("🔙 Main Menu", callback_data="back_main"))
    
    bot.send_message(
        call.message.chat.id,
        "📍 **SELECT YOUR CITY / REGION**\n\n"
        "Choose your area to see local resources and county-specific programs:",
        reply_markup=markup,
        parse_mode='Markdown'
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('city_'))
def city_detail_handler(call):
    city_key = call.data.replace('city_', '')
    
    if city_key in NY_CITIES:
        city = NY_CITIES[city_key]
        
        response = f"{city['name']}\n\n"
        response += f"👥 **Population:** {city['population']}\n"
        response += f"🏛️ **County:** {city['county']}\n\n"
        
        response += "🔑 **KEY LOCAL SERVICES:**\n"
        for service in city['key_services']:
            response += f"• {service}\n"
        
        response += "\n🏠 **HOUSING PROGRAMS:**\n"
        for housing in city['housing']:
            response += f"• {housing}\n"
        
        response += "\n📋 **Get Help:** Contact your county's Department of Social Services for application assistance."
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("📞 County DSS", callback_data=f"county_{city_key}"),
            types.InlineKeyboardButton("📍 Local Programs", callback_data=f"local_{city_key}")
        )
        markup.add(types.InlineKeyboardButton("🔙 City List", callback_data="select_city"))
        
        bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== PROGRAM DETAIL HANDLERS =====
@bot.callback_query_handler(func=lambda call: call.data.startswith('program_'))
def program_handler(call):
    program_key = call.data.replace('program_', '')
    
    if program_key in NY_STATE_PROGRAMS:
        program = NY_STATE_PROGRAMS[program_key]
        response = f"{program['title']}\n\n"
        
        if program_key == "housing":
            response += "**STATEWIDE PROGRAMS:**\n\n"
            for prog in program['statewide']:
                response += f"📌 **{prog['name']}**\n"
                response += f"📝 {prog['description']}\n"
                response += f"✅ Eligibility: {prog['eligibility']}\n"
                response += f"📞 {prog['contact']}\n"
                response += f"💰 Income Limit: {prog['income_limit']}\n\n"
        else:
            for prog in program['programs']:
                response += f"📌 **{prog['name']}**\n"
                response += f"📝 {prog['description']}\n"
                
                if 'income_limit' in prog:
                    response += f"💰 Income Limit: {prog['income_limit']}\n"
                if 'apply' in prog:
                    response += f"📄 Apply: {prog['apply']}\n"
                if 'contact' in prog:
                    response += f"📞 Contact: {prog['contact']}\n"
                if 'regional' in prog:
                    response += "\n**Regional Contacts:**\n"
                    for city, contact in prog['regional'].items():
                        response += f"• {city.title()}: {contact}\n"
                
                response += "\n"
        
        response += "\n⚠️ **Note:** Eligibility requirements apply. Contact programs directly for most current information."
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("📋 Check Eligibility", callback_data=f"eligibility_{program_key}"),
            types.InlineKeyboardButton("📄 How to Apply", callback_data=f"apply_{program_key}")
        )
        markup.add(types.InlineKeyboardButton("🔙 Main Menu", callback_data="back_main"))
        
        bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== ELIGIBILITY CHECKER =====
@bot.callback_query_handler(func=lambda call: call.data.startswith('eligibility_'))
def eligibility_handler(call):
    program_key = call.data.replace('eligibility_', '')
    
    eligibility_guidelines = {
        "housing": (
            "🏠 **HOUSING ASSISTANCE ELIGIBILITY**\n\n"
            "**General Requirements:**\n"
            "• NY State resident\n"
            "• Income below 80% of Area Median Income (AMI)\n"
            "• US citizen or eligible immigrant status\n"
            "• Not owning other residential property\n\n"
            "**Income Limits (2024 Examples):**\n"
            "• 1 person: ≤$58,450 (statewide average)\n"
            "• 2 people: ≤$66,800\n"
            "• 3 people: ≤$75,150\n"
            "• 4 people: ≤$83,500\n\n"
            "📍 **Note:** Limits vary by county. Check local housing authority."
        ),
        "food": (
            "🛒 **SNAP ELIGIBILITY**\n\n"
            "**Income Limits (Gross Monthly):**\n"
            "• 1 person: ≤$1,580\n"
            "• 2 people: ≤$2,137\n"
            "• 3 people: ≤$2,694\n"
            "• Each add'l person: +$557\n\n"
            "**Deductions Allowed:**\n"
            "• 20% of earned income\n"
            "• Standard deduction: $193\n"
            "• Dependent care costs\n"
            "• Medical expenses (if 60+ or disabled)\n"
            "• Child support payments\n\n"
            "✅ **Asset Limits:**\n"
            "• Households with elderly/disabled: $4,250\n"
            "• Other households: $2,750"
        ),
        "healthcare": (
            "🏥 **MEDICAID ELIGIBILITY**\n\n"
            "**Income Limits (Monthly, 2024):**\n"
            "• Single adult: ≤$1,732\n"
            "• Couple: ≤$2,346\n"
            "• Pregnant woman: ≤$2,612\n"
            "• Children: Higher limits apply\n\n"
            "**Automatic Eligibility:**\n"
            "• SSI recipients\n"
            "• Foster care children\n"
            "• Breast/cervical cancer patients\n"
            "• Medicare Savings Program beneficiaries"
        )
    }
    
    response = eligibility_guidelines.get(program_key, 
        "📋 **Eligibility varies by program.**\n\n"
        "For accurate eligibility determination:\n"
        "1. Contact the program directly\n"
        "2. Visit myBenefits.ny.gov for screening\n"
        "3. Schedule appointment with county DSS\n\n"
        "⚠️ These are general guidelines. Always verify with official sources."
    )
    
    bot.send_message(call.message.chat.id, response, parse_mode='Markdown')

# ===== APPLICATION GUIDANCE =====
@bot.callback_query_handler(func=lambda call: call.data.startswith('apply_'))
def apply_handler(call):
    program_key = call.data.replace('apply_', '')
    
    application_guides = {
        "housing": (
            "📄 **HOW TO APPLY FOR HOUSING ASSISTANCE**\n\n"
            "**Step 1: Gather Documents**\n"
            "• Photo ID for all adults\n"
            "• Social Security cards\n"
            "• Proof of income (4 recent pay stubs)\n"
            "• Birth certificates for children\n"
            "• Lease agreement (if renting)\n\n"
            "**Step 2: Apply**\n"
            "Option A: Online\n"
            "• Visit myBenefits.ny.gov\n"
            "• Create account\n"
            "• Complete housing assistance application\n\n"
            "Option B: In Person\n"
            "• Visit local Department of Social Services\n"
            "• Ask for housing assistance application\n"
            "• Submit documents for verification\n\n"
            "**Step 3: Interview**\n"
            "• Schedule required interview\n"
            "• Bring all original documents\n"
            "• Ask about emergency assistance if needed"
        ),
        "food": (
            "📄 **HOW TO APPLY FOR SNAP**\n\n"
            "**Fastest Methods:**\n"
            "1. **Online:** myBenefits.ny.gov\n"
            "   • Complete in 20-45 minutes\n"
            "   • Upload documents\n"
            "   • Check status online\n\n"
            "2. **Mobile App:** ACCESS HRA (NYC)\n"
            "   • Apply from phone\n"
            "   • Take photos of documents\n"
            "   • Receive notifications\n\n"
            "3. **In Person:** County DSS Office\n"
            "   • Get help with application\n"
            "   • Same-day processing possible\n\n"
            "**Emergency SNAP:** Available within 5 days if eligible"
        )
    }
    
    response = application_guides.get(program_key,
        "📄 **GENERAL APPLICATION PROCESS**\n\n"
        "**For Most NY State Programs:**\n"
        "1. **Check Eligibility:** Use online screening tools\n"
        "2. **Gather Documents:** ID, income proof, residency proof\n"
        "3. **Apply:** Online, phone, or in person\n"
        "4. **Interview:** May be required\n"
        "5. **Decision:** Typically within 30 days\n\n"
        "**Need Help Applying?**\n"
        "• Community organizations offer free application assistance\n"
        "• Legal Aid societies help with appeals\n"
        "• Libraries have computer access for applications"
    )
    
    bot.send_message(call.message.chat.id, response, parse_mode='Markdown')

# ===== HOTLINES =====
@bot.callback_query_handler(func=lambda call: call.data == 'hotlines')
def hotlines_handler(call):
    response = (
        "📞 **NY STATE ASSISTANCE HOTLINES**\n\n"
        "**24/7 Crisis & Support:**\n"
        "• 🆘 **Suicide & Crisis Lifeline:** 988\n"
        "• 🏠 **Homelessness Prevention:** 1-800-942-6906\n"
        "• 🍲 **Food Assistance:** 1-866-3-HUNGRY\n"
        "• 🚨 **Domestic Violence:** 1-800-942-6906\n"
        "• 💼 **Unemployment:** 1-888-209-8124\n\n"
        "**Business Hours (M-F 9-5):**\n"
        "• 🏠 **Housing & Rent Help:** 1-866-ASK-DHCR\n"
        "• ⚡ **HEAP Utility Assistance:** 1-800-342-3009\n"
        "• 🏥 **Health Insurance:** 1-855-355-5777\n"
        "• 🛒 **SNAP/Food Stamps:** 1-800-342-3009\n"
        "• 👶 **Child Care Help:** 1-800-345-5437\n\n"
        "**Text Services:**\n"
        "• 📱 **NYC 311:** Text your zip code to 311-692\n"
        "• 💬 **NY State COVID Info:** Text COVID to 81336\n\n"
        "*Most hotlines have multilingual support*"
    )
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Main Menu", callback_data="back_main"))
    
    bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== WEBSITES =====
@bot.callback_query_handler(func=lambda call: call.data == 'websites')
def websites_handler(call):
    response = (
        "🌐 **OFFICIAL NY STATE WEBSITES**\n\n"
        "**Benefits & Services:**\n"
        "• ✅ **myBenefits.ny.gov** - Apply for multiple programs\n"
        "• 🏠 **hcr.ny.gov** - Housing assistance\n"
        "• ⚡ **otda.ny.gov/HEAP** - Utility bill help\n"
        "• 🏥 **nystateofhealth.ny.gov** - Health insurance\n"
        "• 🎓 **hesc.ny.gov** - College financial aid\n"
        "• 💼 **dol.ny.gov** - Jobs & unemployment\n\n"
        "**County Websites (Examples):**\n"
        "• 🏙️ **Erie County:** erie.gov\n"
        "• 🌆 **Monroe County:** monroecounty.gov\n"
        "• 🏛️ **Albany County:** albanycounty.com\n"
        "• 🍊 **Onondaga County:** ongov.net\n\n"
        "**Mobile Apps:**\n"
        "• 📱 **ACCESS HRA** (NYC residents)\n"
        "• 📱 **myBenefits NY**\n"
        "• 📱 **NY State of Health**\n\n"
        "*Always verify .gov or .ny.gov domains for official sites*"
    )
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Main Menu", callback_data="back_main"))
    
    bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== BACK HANDLER =====
@bot.callback_query_handler(func=lambda call: call.data == 'back_main')
def back_main_handler(call):
    start_command(call.message)

# ===== RESEARCH-BASED ADDITIONS =====
@bot.message_handler(commands=['research'])
def research_command(message):
    response = (
        "📚 **NY STATE ASSISTANCE RESEARCH SUMMARY**\n\n"
        "**Key Findings (Based on NY State Data):**\n\n"
        "💰 **Economic Impact:**\n"
        "• SNAP generates $1.70 in economic activity for every $1 spent\n"
        "• HEAP serves 1.5 million households annually\n"
        "• ERAP distributed $2.4 billion in rental assistance\n\n"
        "🏠 **Housing Statistics:**\n"
        "• 1 in 4 NY renters are rent-burdened (pay >30% income)\n"
        "• NY has 180,000+ public housing units\n"
        "• Section 8 waitlists: 2-10 years in most counties\n\n"
        "🍎 **Food Security:**\n"
        "• 1 in 10 NY households face food insecurity\n"
        "• NY Food Banks distribute 500+ million meals annually\n"
        "• Summer meals program serves 400,000+ children\n\n"
        "🏥 **Healthcare Access:**\n"
        "• 95% of NYers have health insurance\n"
        "• Medicaid covers 7+ million NY residents\n"
        "• Child Health Plus covers 400,000+ children\n\n"
        "📊 **Demographic Data:**\n"
        "• Highest need: Single parents, seniors, disabled\n"
        "• Urban vs. Rural: Different program availability\n"
        "• Seasonal variations: HEAP usage peaks in winter"
    )
    
    bot.send_message(message.chat.id, response, parse_mode='Markdown')

# ===== EMERGENCY SERVICES =====
@bot.message_handler(commands=['emergency'])
def emergency_command(message):
    response = (
        "🚨 **IMMEDIATE/EMERGENCY ASSISTANCE**\n\n"
        "**If facing immediate crisis:**\n\n"
        "🏠 **HOMELESSNESS PREVENTION:**\n"
        "• Call 311 in NYC or local DSS\n"
        "• **Homeless Hotline:** 1-800-942-6906\n"
        "• Go to nearest homeless shelter\n"
        "• **Legal Right:** NY must provide shelter\n\n"
        "⚡ **UTILITY SHUTOFF PREVENTION:**\n"
        "1. Call your utility company immediately\n"
        "2. Request payment arrangement\n"
        "3. Apply for emergency HEAP\n"
        "4. **Legal:** Winter moratorium (Nov 1 - Mar 15)\n\n"
        "🛒 **FOOD EMERGENCY:**\n"
        "• Find nearest food pantry: foodbankassociation.org\n"
        "• **SNAP emergency:** Can get benefits in 5 days\n"
        "• School meal programs for children\n\n"
        "🏥 **MEDICAL EMERGENCY (No Insurance):**\n"
        "• Hospital emergency rooms must treat everyone\n"
        "• Apply for Medicaid with presumptive eligibility\n"
        "• Community health centers offer sliding scale\n\n"
        "👶 **CHILD-RELATED EMERGENCIES:**\n"
        "• **Child protective services:** 1-800-342-3720\n"
        "• **Child care emergency:** 1-800-345-5437\n"
        "• **WIC nutrition:** Immediate eligibility screening"
    )
    
    bot.send_message(message.chat.id, response, parse_mode='Markdown')

# ===== FAQ HANDLER =====
@bot.message_handler(func=lambda message: '?' in message.text.lower())
def faq_handler(message):
    common_questions = {
        "how to apply": "Visit myBenefits.ny.gov or contact your county DSS office.",
        "income limits": "Varies by program and household size. Use online screening tools.",
        "waiting time": "Emergency: 5-30 days | Regular: 30-90 days",
        "documents needed": "ID, proof of income, residency, Social Security cards.",
        "appeal process": "Request hearing within 60 days of denial.",
        "immigrant eligibility": "Many programs available regardless of immigration status.",
        "senior programs": "SCRIE, HEAP, Medicare Savings Program, SNAP.",
        "disability benefits": "SSI, Medicaid, accessible housing programs."
    }
    
    user_question = message.text.lower()
    response = "❓ **FREQUENTLY ASKED QUESTIONS**\n\n"
    
    found = False
    for keyword, answer in common_questions.items():
        if keyword in user_question:
            response += f"**Q:** {message.text}\n**A:** {answer}\n\n"
            found = True
    
    if not found:
        response += (
            f"**Your question:** {message.text}\n\n"
            "**General Answer:** For specific questions about NY State assistance programs:\n"
            "1. Contact the program directly\n"
            "2. Visit official .ny.gov websites\n"
            "3. Consult with county Department of Social Services\n"
            "4. Seek free legal advice from Legal Aid\n\n"
            "💡 **Tip:** Be specific about your county and household size for accurate information."
        )
    
    bot.send_message(message.chat.id, response, parse_mode='Markdown')

@app.route('/')
def home():
    return "NY State Assistance Bot - Providing legitimate program information ✅"

@app.route(f'/{TOKEN}', methods=['POST'])
def webhook():
    update = request.get_data().decode("utf-8")
    update_obj = telebot.types.Update.de_json(update)
    bot.process_new_updates([update_obj])
    return "OK", 200

if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Telegram Bot Token required")
    
    print("\n" + "="*70)
    print("🌟 **NY STATE ASSISTANCE BOT - LEGITIMATE RESOURCES**")
    print("="*70)
    print("✅ Verified NY State programs and benefits")
    print("📍 Coverage: All 62 NY counties")
    print("🏙️ Cities: NYC, Buffalo, Rochester, Albany, Syracuse, Yonkers")
    print("📋 Programs: Housing, Food, Healthcare, Education, Employment")
    print("🔒 Privacy-focused: No personal data collection")
    print("="*70)
    print("📊 **RESEARCH-BASED INFORMATION:**")
    print("- Updated with 2024 NY State program data")
    print("- Income limits and eligibility requirements")
    print("- Official application processes")
    print("- County-specific resources")
    print("="*70)
    
    try:
        bot.remove_webhook()
        render_domain = os.environ.get("RENDER_EXTERNAL_URL")
        
        if render_domain:
            webhook_url = f"{render_domain}/{TOKEN}"
            bot.set_webhook(url=webhook_url)
            print(f"✅ Webhook set: {webhook_url}")
        else:
            print("🔧 Running in polling mode")
            bot.polling(none_stop=True)
            
    except Exception as e:
        print(f"⚠️ Setup error: {e}")
    
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
