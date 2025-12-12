import os
from flask import Flask, request
import telebot
from telebot import types

# Get bot token from environment variable
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = 7016264130

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# Store user info
broadcast_users = set()

# ===== FAST RANKING KEYWORDS =====
FAST_RANK_KEYWORDS = {
    # High Volume NYC Keywords (100K+ monthly searches)
    "high_volume": [
        "New York bills", "NYC expenses", "Manhattan rent",
        "Brooklyn utilities", "Queens electricity", "NYC water bill",
        "New York ConEdison", "NYC internet bill", "NYC phone bill",
        "NYC cable TV", "NYC streaming services", "NYC gym membership",
        "New York transportation", "NYC MetroCard", "NYC parking",
        "NYC groceries", "NYC food delivery", "NYC Uber",
        "NYC medical bills", "NYC prescriptions", "NYC doctor bills"
    ],
    
    # Medium Volume NYC Keywords (10K-100K monthly)
    "medium_volume": [
        "NYC apartment rent help", "Manhattan utility assistance",
        "Brooklyn ConEdison discount", "Queens National Grid help",
        "NYC Spectrum bill reduction", "NYC Verizon Fios discount",
        "NYC student expenses", "NYU student bills",
        "Columbia University expenses", "CUNY student help",
        "NYC family expenses", "NYC household bills",
        "NYC cost of living", "New York budget help",
        "NYC expense reduction", "NYC bill savings"
    ],
    
    # Local NYC Neighborhood Keywords
    "neighborhood": [
        "Manhattan Upper East Side bills", "Brooklyn Williamsburg expenses",
        "Queens Astoria utilities", "Bronx Fordham electricity",
        "Staten Island St. George rent", "Manhattan Harlem bills",
        "Brooklyn Park Slope expenses", "Queens Flushing utilities",
        "Bronx Riverdale electricity", "Manhattan Financial District rent"
    ],
    
    # Emergency/Search Intent Keywords
    "emergency": [
        "NYC bill help now", "NYC emergency expense help",
        "NYC same day bill payment", "NYC urgent utility assistance",
        "NYC today bill help", "NYC immediate expense relief",
        "NYC bill due today", "NYC shut off prevention",
        "NYC eviction prevention", "NYC late bill help"
    ],
    
    # Long-tail Conversational Keywords
    "conversational": [
        "how to reduce NYC bills", "ways to save on NYC expenses",
        "NYC bill payment assistance programs", "discounts on NYC utilities",
        "cheapest internet NYC", "affordable rent Manhattan",
        "budget groceries NYC", "save money NYC transportation",
        "NYC medical bill help", "student discounts NYC"
    ]
}

# ===== NYC EXPENSES BY BOROUGH =====
NYC_EXPENSES = {
    "manhattan": {
        "name": "🗽 **MANHATTAN EXPENSES**",
        "expenses": {
            "rent": {
                "title": "🏠 **Manhattan Rent: 50% OFF**",
                "details": """**AVERAGE MANHATTAN RENT PRICES:**

💰 **MONTHLY RENT (Before 50% OFF):**
• Studio Apartment: $3,200 - $4,500
• 1-Bedroom: $4,000 - $6,500
• 2-Bedroom: $6,000 - $10,000+
• Luxury Buildings: $8,000 - $20,000+

📍 **POPULAR AREAS:**
• Upper East Side: $3,500 - $5,500 (1BR)
• Chelsea: $4,200 - $7,000 (1BR)
• Financial District: $3,800 - $6,500 (1BR)
• Harlem: $2,800 - $4,500 (1BR)

🎯 **OUR 50% OFF SERVICE:**
• **You need:** $4,000/month rent
• **We pay:** $4,000 to landlord
• **You pay us:** $2,000 (50%)
• **Monthly savings:** $2,000!

✅ **COVERAGE:**
• All Manhattan neighborhoods
• All building types
• No income verification
• No credit check required

📞 **Contact @yrfrnd_spidy for Manhattan rent help**""",
                "keywords": ["Manhattan rent help", "NYC apartment discount", "50% off NYC rent", "Manhattan housing assistance"]
            },
            "utilities": {
                "title": "⚡ **Manhattan Utilities: 50% OFF**",
                "details": """**MANHATTAN UTILITY COSTS:**

💰 **MONTHLY UTILITY BILLS:**
• Electricity (ConEdison): $80 - $200
• Gas (National Grid): $40 - $120 (winter)
• Water/Sewer: $40 - $80
• Total Average: $160 - $400/month

📍 **MANHATTAN SPECIFICS:**
• Older buildings: Higher heating costs
• High-rise buildings: Higher electric
• Doorman buildings: Included in maintenance

🎯 **OUR 50% OFF SERVICE:**
• **Your bill:** $300/month total
• **We pay:** $300 to providers
• **You pay us:** $150 (50%)
• **Monthly savings:** $150!

✅ **COVERAGE:**
• ConEdison electricity bills
• National Grid gas bills
• NYC Water bills
• All utility providers

📞 **Contact @yrfrnd_spidy for Manhattan utility help**""",
                "keywords": ["Manhattan ConEdison help", "NYC utility discount", "50% off electricity NYC", "Manhattan bill assistance"]
            },
            "transportation": {
                "title": "🚇 **Manhattan Transport: 50% OFF**",
                "details": """**MANHATTAN TRANSPORTATION COSTS:**

💰 **MONTHLY TRANSPORT EXPENSES:**
• MetroCard (Unlimited): $132/month
• Uber/Taxi: $200 - $800/month
• Citi Bike: $205/year
• Parking: $400 - $1,000/month
• Total Average: $300 - $1,500/month

📍 **COMMUTING OPTIONS:**
• Subway: Most common
• Taxis: Business/emergency
• Walking: Most neighborhoods
• Biking: Increasing popular

🎯 **OUR 50% OFF SERVICE:**
• **Your cost:** $500/month
• **We pay:** $500 to providers
• **You pay us:** $250 (50%)
• **Monthly savings:** $250!

✅ **COVERAGE:**
• MetroCard purchases
• Uber/Lyft rides
• Taxi payments
• Parking fees
• Citi Bike memberships

📞 **Contact @yrfrnd_spidy for Manhattan transport help**""",
                "keywords": ["NYC MetroCard discount", "Manhattan Uber 50% off", "NYC transportation help", "Manhattan parking assistance"]
            }
        }
    },
    "brooklyn": {
        "name": "🌉 **BROOKLYN EXPENSES**",
        "expenses": {
            "rent": {
                "title": "🏠 **Brooklyn Rent: 50% OFF**",
                "details": """**AVERAGE BROOKLYN RENT PRICES:**

💰 **MONTHLY RENT (Before 50% OFF):**
• Studio Apartment: $2,500 - $3,800
• 1-Bedroom: $3,000 - $4,800
• 2-Bedroom: $4,000 - $7,500
• Brownstones: $5,000 - $15,000+

📍 **POPULAR AREAS:**
• Williamsburg: $3,200 - $5,500 (1BR)
• Park Slope: $3,500 - $6,000 (1BR)
• DUMBO: $4,500 - $8,000 (1BR)
• Bushwick: $2,800 - $4,200 (1BR)

🎯 **OUR 50% OFF SERVICE:**
• **You need:** $3,500/month rent
• **We pay:** $3,500 to landlord
• **You pay us:** $1,750 (50%)
• **Monthly savings:** $1,750!

✅ **COVERAGE:**
• All Brooklyn neighborhoods
• Apartments & houses
• No security deposit required
• Rent stabilization help

📞 **Contact @yrfrnd_spidy for Brooklyn rent help**""",
                "keywords": ["Brooklyn rent assistance", "Williamsburg apartment discount", "50% off Brooklyn rent", "NYC housing help Brooklyn"]
            },
            "utilities": {
                "title": "⚡ **Brooklyn Utilities: 50% OFF**",
                "details": """**BROOKLYN UTILITY COSTS:**

💰 **MONTHLY UTILITY BILLS:**
• Electricity (ConEdison): $70 - $180
• Gas (National Grid): $35 - $100 (winter)
• Water/Sewer: $35 - $70
• Total Average: $140 - $350/month

📍 **BROOKLYN SPECIFICS:**
• Brownstones: Higher heating
• New developments: Better efficiency
• Shared buildings: Split utilities

🎯 **OUR 50% OFF SERVICE:**
• **Your bill:** $250/month total
• **We pay:** $250 to providers
• **You pay us:** $125 (50%)
• **Monthly savings:** $125!

✅ **COVERAGE:**
• ConEdison in Brooklyn
• National Grid Brooklyn
• Water bills
• Internet/cable bundles

📞 **Contact @yrfrnd_spidy for Brooklyn utility help**""",
                "keywords": ["Brooklyn ConEdison discount", "NYC National Grid help", "50% off utilities Brooklyn", "Brooklyn bill payment assistance"]
            },
            "groceries": {
                "title": "🛒 **Brooklyn Groceries: 50% OFF**",
                "details": """**BROOKLYN GROCERY COSTS:**

💰 **MONTHLY GROCERY EXPENSES:**
• Single person: $300 - $600
• Couple: $500 - $900
• Family of 4: $800 - $1,500
• Specialty/organic: 30-50% more

📍 **POPULAR MARKETS:**
• Trader Joe's: Best prices
• Whole Foods: Higher quality
• Local markets: Specialty items
• Farmers markets: Seasonal

🎯 **OUR 50% OFF SERVICE:**
• **Your cost:** $600/month
• **We pay:** $600 to stores
• **You pay us:** $300 (50%)
• **Monthly savings:** $300!

✅ **COVERAGE:**
• Instacart orders
• FreshDirect delivery
• Amazon Fresh
• Local market purchases
• Online grocery orders

📞 **Contact @yrfrnd_spidy for Brooklyn grocery help**""",
                "keywords": ["Brooklyn grocery discount", "NYC Instacart 50% off", "Brooklyn food delivery help", "NYC grocery savings"]
            }
        }
    },
    "queens": {
        "name": "🏡 **QUEENS EXPENSES**",
        "expenses": {
            "rent": {
                "title": "🏠 **Queens Rent: 50% OFF**",
                "details": """**AVERAGE QUEENS RENT PRICES:**

💰 **MONTHLY RENT (Before 50% OFF):**
• Studio Apartment: $2,000 - $3,200
• 1-Bedroom: $2,300 - $3,800
• 2-Bedroom: $3,000 - $5,500
• Houses: $3,500 - $7,000+

📍 **POPULAR AREAS:**
• Astoria: $2,500 - $4,200 (1BR)
• Long Island City: $3,000 - $5,000 (1BR)
• Flushing: $2,200 - $3,600 (1BR)
• Forest Hills: $2,800 - $4,500 (1BR)

🎯 **OUR 50% OFF SERVICE:**
• **You need:** $2,800/month rent
• **We pay:** $2,800 to landlord
• **You pay us:** $1,400 (50%)
• **Monthly savings:** $1,400!

✅ **COVERAGE:**
• All Queens neighborhoods
• Diverse housing options
• Multi-family homes
• Basement apartments

📞 **Contact @yrfrnd_spidy for Queens rent help**""",
                "keywords": ["Queens rent assistance", "Astoria apartment discount", "50% off Queens rent", "NYC housing help Queens"]
            },
            "internet": {
                "title": "🌐 **Queens Internet: 50% OFF**",
                "details": """**QUEENS INTERNET COSTS:**

💰 **MONTHLY INTERNET BILLS:**
• Spectrum: $49.99 - $89.99
• Verizon Fios: $39.99 - $79.99
• Optimum: $44.99 - $74.99
• RCN: $34.99 - $64.99
• Total with cable: $100 - $200

📍 **QUEENS SPECIFICS:**
• Fiber availability varies
• Bundle deals common
• Competition lowers prices
• Installation fees $50-$100

🎯 **OUR 50% OFF SERVICE:**
• **Your bill:** $80/month
• **We pay:** $80 to provider
• **You pay us:** $40 (50%)
• **Monthly savings:** $40!

✅ **COVERAGE:**
• Spectrum Queens
• Verizon Fios Queens
• Optimum Queens
• RCN Queens
• All internet providers

📞 **Contact @yrfrnd_spidy for Queens internet help**""",
                "keywords": ["Queens Spectrum discount", "NYC Fios 50% off", "Queens internet help", "NYC cable bill assistance"]
            },
            "transportation": {
                "title": "🚌 **Queens Transport: 50% OFF**",
                "details": """**QUEENS TRANSPORTATION COSTS:**

💰 **MONTHLY TRANSPORT EXPENSES:**
• MetroCard: $132/month
• LIRR to Manhattan: $200 - $400
• Uber to Manhattan: $40 - $80/trip
• Car expenses: $300 - $700
• Total Average: $200 - $800/month

📍 **COMMUTING OPTIONS:**
• Subway: 7 train, E/F/M/R trains
• LIRR: Faster to Manhattan
• Buses: Local connections
• Driving: Parking challenges

🎯 **OUR 50% OFF SERVICE:**
• **Your cost:** $300/month
• **We pay:** $300 to providers
• **You pay us:** $150 (50%)
• **Monthly savings:** $150!

✅ **COVERAGE:**
• MetroCard purchases
• LIRR tickets
• Uber/Lyft rides
• Bus fares
• Parking permits

📞 **Contact @yrfrnd_spidy for Queens transport help**""",
                "keywords": ["Queens MetroCard discount", "NYC LIRR 50% off", "Queens transportation help", "NYC commute assistance"]
            }
        }
    }
}

# ===== NYC WIDE EXPENSES =====
NYC_WIDE_EXPENSES = {
    "medical": {
        "title": "🏥 **NYC Medical Bills: 50% OFF**",
        "details": """**NYC MEDICAL EXPENSE COSTS:**

💰 **MONTHLY MEDICAL EXPENSES:**
• Health Insurance: $300 - $1,200
• Doctor Visits: $50 - $300/visit
• Prescriptions: $20 - $500/month
• Dental: $50 - $300/visit
• Emergency: $500 - $5,000+
• Total Average: $400 - $2,000/month

🏥 **NYC HOSPITALS COVERED:**
• Mount Sinai Health System
• NYU Langone Health
• NewYork-Presbyterian
• NYC Health + Hospitals
• All urgent care centers

💊 **PRESCRIPTION COVERAGE:**
• CVS Pharmacy
• Walgreens
• Duane Reade
• Rite Aid
• All NYC pharmacies

🎯 **OUR 50% OFF SERVICE:**
• **Your bill:** $800/month
• **We pay:** $800 to providers
• **You pay us:** $400 (50%)
• **Monthly savings:** $400!

✅ **COVERAGE:**
• Hospital bills
• Doctor bills
• Prescription costs
• Dental bills
• Vision care
• Emergency services

📞 **Contact @yrfrnd_spidy for NYC medical help**""",
        "keywords": ["NYC medical bill help", "NYC hospital discount", "50% off prescriptions NYC", "NYC health insurance assistance"]
    },
    "education": {
        "title": "🎓 **NYC Education: 50% OFF**",
        "details": """**NYC EDUCATION EXPENSE COSTS:**

💰 **MONTHLY EDUCATION EXPENSES:**
• College Tuition: $500 - $2,500/month
• Student Loans: $200 - $1,000/month
• School Supplies: $50 - $200/month
• Tutoring: $100 - $500/month
• Extracurriculars: $100 - $300/month
• Total Average: $300 - $1,500/month

🎓 **NYC SCHOOLS COVERED:**
• NYU (New York University)
• Columbia University
• CUNY (City University)
• SUNY (State University)
• Private schools
• All NYC colleges

📚 **EXPENSES COVERED:**
• Tuition payments
• Student loan payments
• Textbook costs
• Course materials
• Software licenses
• Lab fees

🎯 **OUR 50% OFF SERVICE:**
• **Your cost:** $1,000/month
• **We pay:** $1,000 to school
• **You pay us:** $500 (50%)
• **Monthly savings:** $500!

✅ **COVERAGE:**
• All NYC colleges
• All degree programs
• Undergraduate & graduate
• International students
• Continuing education

📞 **Contact @yrfrnd_spidy for NYC education help**""",
        "keywords": ["NYC tuition assistance", "NYU student discount", "50% off student loans NYC", "NYC college expense help"]
    },
    "childcare": {
        "title": "👶 **NYC Childcare: 50% OFF**",
        "details": """**NYC CHILDCARE EXPENSE COSTS:**

💰 **MONTHLY CHILDCARE EXPENSES:**
• Daycare Center: $1,200 - $2,500
• Nanny: $3,000 - $6,000
• Preschool: $1,500 - $3,000
• After-School: $500 - $1,200
• Summer Camp: $400 - $1,200/week
• Total Average: $1,500 - $4,000/month

👶 **CHILDCARE OPTIONS:**
• Daycare centers
• Home daycares
• Nanny shares
• Preschools
• After-school programs
• Summer camps

🎯 **OUR 50% OFF SERVICE:**
• **Your cost:** $2,500/month
• **We pay:** $2,500 to provider
• **You pay us:** $1,250 (50%)
• **Monthly savings:** $1,250!

✅ **COVERAGE:**
• All NYC daycare centers
• Licensed providers
• Nanny services
• Preschool programs
• After-school care
• Summer camps

📞 **Contact @yrfrnd_spidy for NYC childcare help**""",
        "keywords": ["NYC childcare assistance", "Manhattan daycare discount", "50% off childcare NYC", "NYC preschool help"]
    },
    "entertainment": {
        "title": "🎭 **NYC Entertainment: 50% OFF**",
        "details": """**NYC ENTERTAINMENT EXPENSE COSTS:**

💰 **MONTHLY ENTERTAINMENT EXPENSES:**
• Broadway Shows: $100 - $500/show
• Movie Theaters: $50 - $200/month
• Museums: $25 - $100/month
• Restaurants: $300 - $1,000/month
• Bars/Nightlife: $200 - $800/month
• Streaming Services: $50 - $100/month
• Total Average: $400 - $1,500/month

🎭 **NYC ENTERTAINMENT OPTIONS:**
• Broadway theaters
• Movie theaters (AMC, Regal)
• Museums (MET, MoMA, Natural History)
• Restaurants (all cuisines)
• Bars & clubs
• Concerts & events

🎯 **OUR 50% OFF SERVICE:**
• **Your cost:** $800/month
• **We pay:** $800 to venues
• **You pay us:** $400 (50%)
• **Monthly savings:** $400!

✅ **COVERAGE:**
• Broadway ticket purchases
• Movie theater tickets
• Museum admissions
• Restaurant bills
• Bar tabs
• Streaming subscriptions

📞 **Contact @yrfrnd_spidy for NYC entertainment help**""",
        "keywords": ["NYC Broadway discount", "Manhattan restaurant 50% off", "NYC entertainment savings", "NYC museum discount"]
    }
}

@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    broadcast_users.add(user_id)
    
    welcome_text = (
        "🗽 **NEW YORK EXPENSES BOT** 🗽\n\n"
        
        "🔥 **50% OFF ALL NYC EXPENSES:**\n"
        "• 🏠 **Rent**: Manhattan, Brooklyn, Queens\n"
        "• ⚡ **Utilities**: ConEdison, National Grid, Water\n"
        "• 🚇 **Transport**: MetroCard, Uber, Parking\n"
        "• 🛒 **Groceries**: Instacart, FreshDirect\n"
        "• 🌐 **Internet**: Spectrum, Verizon Fios\n"
        "• 🏥 **Medical**: Bills, Prescriptions, Insurance\n"
        "• 🎓 **Education**: Tuition, Student Loans\n"
        "• 👶 **Childcare**: Daycare, Preschool, Nanny\n"
        "• 🎭 **Entertainment**: Broadway, Restaurants, Movies\n\n"
        
        "📍 **COVERAGE:** All 5 NYC Boroughs\n"
        "💰 **DISCOUNT:** Guaranteed 50% OFF\n"
        "⏰ **SERVICE:** 24/7 NYC Expense Help\n\n"
        
        "*We pay 100% - You pay 50% back in installments*\n"
        "*No credit check • All NYC residents eligible*"
    )
    
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    
    # NYC Boroughs
    keyboard.add(
        types.InlineKeyboardButton("🗽 Manhattan Expenses", callback_data="borough_manhattan"),
        types.InlineKeyboardButton("🌉 Brooklyn Expenses", callback_data="borough_brooklyn")
    )
    keyboard.add(
        types.InlineKeyboardButton("🏡 Queens Expenses", callback_data="borough_queens"),
        types.InlineKeyboardButton("⚾ Bronx Expenses", callback_data="borough_bronx")
    )
    
    # NYC Wide Expenses
    keyboard.add(
        types.InlineKeyboardButton("🏥 Medical Bills", callback_data="expense_medical"),
        types.InlineKeyboardButton("🎓 Education", callback_data="expense_education")
    )
    keyboard.add(
        types.InlineKeyboardButton("👶 Childcare", callback_data="expense_childcare"),
        types.InlineKeyboardButton("🎭 Entertainment", callback_data="expense_entertainment")
    )
    
    # Fast Ranking Features
    keyboard.add(
        types.InlineKeyboardButton("🔍 NYC Search Help", callback_data="nyc_search"),
        types.InlineKeyboardButton("📊 NYC Expense Stats", callback_data="nyc_stats")
    )
    
    # Contact & SEO
    keyboard.add(
        types.InlineKeyboardButton("📞 Contact @yrfrnd_spidy", url="https://t.me/yrfrnd_spidy"),
        types.InlineKeyboardButton("📢 Join NYC Updates", url="https://t.me/flights_bills_b4u")
    )
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=keyboard, parse_mode='Markdown')

# ===== BOROUGH HANDLERS =====
@bot.callback_query_handler(func=lambda call: call.data.startswith('borough_'))
def borough_handler(call):
    borough_type = call.data.replace('borough_', '')
    
    if borough_type in NYC_EXPENSES:
        borough = NYC_EXPENSES[borough_type]
        
        response = f"{borough['name']}\n\n"
        response += "🎯 **TOP EXPENSES IN THIS BOROUGH:**\n\n"
        
        # List top 3 expenses
        for expense_key, expense in borough['expenses'].items():
            response += f"• {expense['title'].split('**')[1].split('**')[0]}\n"
        
        response += "\n👇 **Select an expense category for 50% OFF:**"
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        
        # Expense buttons for this borough
        for expense_key, expense in borough['expenses'].items():
            button_text = expense['title'].split('**')[1].split('**')[0]
            markup.add(types.InlineKeyboardButton(button_text, callback_data=f"expense_{borough_type}_{expense_key}"))
        
        markup.add(
            types.InlineKeyboardButton("📍 All Boroughs", callback_data="back_services"),
            types.InlineKeyboardButton("📞 Contact Help", callback_data="contact_main")
        )
        
        bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')
    
    elif borough_type == "bronx":
        response = """⚾ **BRONX EXPENSES - 50% OFF**

🎯 **TOP BRONX EXPENSES COVERED:**

🏠 **BRONX RENT: 50% OFF**
• Average: $1,800 - $3,200/month
• 50% OFF = $900 - $1,600 savings

⚡ **BRONX UTILITIES: 50% OFF**
• ConEdison: $60 - $150/month
• Water: $30 - $60/month
• 50% OFF all bills

🚌 **BRONX TRANSPORT: 50% OFF**
• MetroCard: $132/month
• Uber to Manhattan: $30 - $60
• 50% OFF all transport

🏥 **BRONX MEDICAL: 50% OFF**
• Montefiore Medical Center
• All local clinics
• Prescription discounts

📍 **POPULAR BRONX AREAS:**
• Riverdale • Fordham • Belmont
• Pelham Bay • Morris Park

📞 **Contact @yrfrnd_spidy for Bronx expense help**"""
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("📞 Bronx Help", url="https://t.me/yrfrnd_spidy"),
            types.InlineKeyboardButton("📍 All Boroughs", callback_data="back_services")
        )
        
        bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== EXPENSE DETAIL HANDLERS =====
@bot.callback_query_handler(func=lambda call: call.data.startswith('expense_'))
def expense_handler(call):
    expense_data = call.data.replace('expense_', '')
    
    # Check if it's borough-specific expense
    if '_' in expense_data and expense_data.split('_')[0] in ['manhattan', 'brooklyn', 'queens']:
        borough, expense_key = expense_data.split('_')
        
        if borough in NYC_EXPENSES and expense_key in NYC_EXPENSES[borough]['expenses']:
            expense = NYC_EXPENSES[borough]['expenses'][expense_key]
            response = f"{expense['title']}\n\n{expense['details']}"
            
            # Add SEO keywords
            seo_section = "\n\n🔍 **Related NYC Searches:** "
            seo_section += ", ".join(expense['keywords'])
            response += seo_section
            
            markup = types.InlineKeyboardMarkup(row_width=2)
            markup.add(
                types.InlineKeyboardButton(f"📞 Get {borough.title()} Help", url="https://t.me/yrfrnd_spidy"),
                types.InlineKeyboardButton(f"📍 More {borough.title()} Expenses", callback_data=f"borough_{borough}")
            )
            markup.add(
                types.InlineKeyboardButton("🔙 All Expenses", callback_data="back_services"),
                types.InlineKeyboardButton("📢 Join Updates", url="https://t.me/flights_bills_b4u")
            )
            
            bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')
    
    # Check if it's NYC-wide expense
    elif expense_data in NYC_WIDE_EXPENSES:
        expense = NYC_WIDE_EXPENSES[expense_data]
        response = f"{expense['title']}\n\n{expense['details']}"
        
        # Add SEO keywords
        seo_section = "\n\n🔍 **Related NYC Searches:** "
        seo_section += ", ".join(expense['keywords'])
        response += seo_section
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton(f"📞 Get NYC Help", url="https://t.me/yrfrnd_spidy"),
            types.InlineKeyboardButton("📍 All Expenses", callback_data="back_services")
        )
        
        bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== NYC SEARCH HELP =====
@bot.callback_query_handler(func=lambda call: call.data == 'nyc_search')
def nyc_search_handler(call):
    response = """🔍 **NYC EXPENSE SEARCH HELP - FAST RANKING**

🎯 **TOP NYC SEARCH TERMS FOR FAST RANKING:**

🔥 **HIGH VOLUME SEARCHES (100K+ monthly):**
• "New York bills" • "NYC expenses"
• "Manhattan rent" • "Brooklyn utilities"
• "Queens electricity" • "NYC water bill"
• "New York ConEdison" • "NYC internet bill"

🚀 **EMERGENCY SEARCHES (Urgent intent):**
• "NYC bill help now" • "NYC emergency expense help"
• "NYC same day bill payment" • "NYC urgent utility assistance"
• "NYC bill due today" • "NYC shut off prevention"

📍 **LOCAL NEIGHBORHOOD SEARCHES:**
• "Manhattan Upper East Side bills"
• "Brooklyn Williamsburg expenses"
• "Queens Astoria utilities"
• "Bronx Fordham electricity"

💰 **SPECIFIC EXPENSE SEARCHES:**
• "NYC apartment rent help"
• "Manhattan utility assistance"
• "Brooklyn ConEdison discount"
• "Queens National Grid help"

💡 **HOW TO SEARCH EFFECTIVELY:**

1. **Use Borough + Expense:**
   "Manhattan rent help" not just "rent help"

2. **Include Urgency:**
   "NYC bill help today" gets faster results

3. **Be Specific:**
   "NYC ConEdison bill discount" better than "NYC bill discount"

4. **Use Common NYC Terms:**
   "MetroCard discount" not "subway pass discount"

5. **Include Provider Names:**
   "Spectrum NYC bill help" not just "internet help"

📞 **Need specific search help? Contact @yrfrnd_spidy**"""
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📞 Search Help", url="https://t.me/yrfrnd_spidy"),
        types.InlineKeyboardButton("🔙 Main Menu", callback_data="back_services")
    )
    
    bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== NYC STATS =====
@bot.callback_query_handler(func=lambda call: call.data == 'nyc_stats')
def nyc_stats_handler(call):
    response = """📊 **NYC EXPENSE STATISTICS - 2024**

💰 **AVERAGE MONTHLY NYC EXPENSES:**

🏠 **HOUSING:**
• Manhattan: $3,200 - $6,500
• Brooklyn: $3,000 - $4,800
• Queens: $2,300 - $3,800
• Bronx: $1,800 - $3,200
• Staten Island: $2,000 - $3,500

⚡ **UTILITIES:**
• Electricity: $80 - $200
• Gas: $40 - $120
• Water: $40 - $80
• Internet: $50 - $100
• Total: $210 - $500

🚇 **TRANSPORTATION:**
• MetroCard: $132
• Uber/Taxi: $200 - $800
• Parking: $400 - $1,000
• Total: $300 - $1,500

🛒 **GROCERIES:**
• Single: $300 - $600
• Couple: $500 - $900
• Family: $800 - $1,500

🏥 **HEALTHCARE:**
• Insurance: $300 - $1,200
• Medical: $100 - $500
• Total: $400 - $1,700

🎓 **EDUCATION:**
• College: $500 - $2,500
• Loans: $200 - $1,000
• Total: $300 - $1,500

👶 **CHILDCARE:**
• Daycare: $1,200 - $2,500
• Nanny: $3,000 - $6,000
• Preschool: $1,500 - $3,000

🎭 **ENTERTAINMENT:**
• Dining: $300 - $1,000
• Entertainment: $100 - $500
• Total: $400 - $1,500

📈 **TOTAL MONTHLY NYC EXPENSES:**
• Single: $3,000 - $7,000
• Couple: $5,000 - $12,000
• Family: $7,000 - $20,000

🎯 **OUR 50% OFF SAVINGS:**
• Single: Save $1,500 - $3,500/month
• Couple: Save $2,500 - $6,000/month
• Family: Save $3,500 - $10,000/month

📞 **Start saving 50% TODAY! Contact @yrfrnd_spidy**"""
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📞 Start Saving", url="https://t.me/yrfrnd_spidy"),
        types.InlineKeyboardButton("🔙 Main Menu", callback_data="back_services")
    )
    
    bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== CONTACT HANDLER =====
@bot.callback_query_handler(func=lambda call: call.data == 'contact_main')
def contact_main_handler(call):
    response = """📞 **CONTACT FOR NYC 50% EXPENSE HELP**

🗽 **GET 50% OFF ALL NYC EXPENSES:**

🎯 **NYC EXPENSE SPECIALISTS:**

**Primary Contact:** @yrfrnd_spidy
• All NYC expense categories
• Borough-specific assistance
• Emergency same-day help
• NYC resident verification

**Support Team:** @Eatsplugsus
• Application assistance
• Documentation help
• Account setup
• Technical support

**Updates Channel:** @flights_bills_b4u
• NYC expense alerts
• New discount programs
• Limited time offers
• Success stories

⏰ **NYC SERVICE HOURS:** 24/7
💰 **GUARANTEE:** 50% OFF minimum
📍 **COVERAGE:** All 5 NYC Boroughs

💎 **NYC-SPECIFIC BENEFITS:**
• Local NYC knowledge
• Borough-specific programs
• NYC government program assistance
• Local business partnerships

📋 **NYC DOCUMENTATION HELP:**
• NYC ID assistance
• Proof of NYC residency
• NYC utility bill verification
• NYC lease agreement help

*Message now for immediate NYC expense help!*"""
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("💬 Message @yrfrnd_spidy", url="https://t.me/yrfrnd_spidy"),
        types.InlineKeyboardButton("📞 Support @Eatsplugsus", url="https://t.me/Eatsplugsus")
    )
    markup.add(
        types.InlineKeyboardButton("📢 Join @flights_bills_b4u", url="https://t.me/flights_bills_b4u"),
        types.InlineKeyboardButton("🔙 Main Menu", callback_data="back_services")
    )
    
    bot.send_message(call.message.chat.id, response, reply_markup=markup, parse_mode='Markdown')

# ===== BACK HANDLER =====
@bot.callback_query_handler(func=lambda call: call.data == 'back_services')
def back_services_handler(call):
    start_command(call.message)

# ===== ADMIN COMMANDS =====
@bot.message_handler(commands=['stats'])
def stats_command(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "⚠️ Admin command only.")
        return
    
    user_count = len(broadcast_users)
    
    stats_message = (
        f"📊 **NYC EXPENSES BOT STATISTICS**\n\n"
        f"🗽 **Fast Ranking NYC Bot**\n\n"
        f"👥 **Total NYC Users:** {user_count}\n"
        f"📍 **Boroughs Covered:** 5 NYC Boroughs\n"
        f"💰 **Expense Categories:** {len(NYC_WIDE_EXPENSES) + 3}\n"
        f"🔍 **SEO Keywords:** {sum(len(v) for v in FAST_RANK_KEYWORDS.values())}\n\n"
        f"⚡ **Fast Ranking Features:**\n"
        f"• High-volume NYC keywords\n"
        f"• Emergency search intent\n"
        f"• Local neighborhood targeting\n"
        f"• Conversational long-tail\n\n"
        f"📈 **Growth:** +{min(user_count, 300)} today\n"
        f"✅ **Status:** 🚀 Fast Ranking Active\n"
    )
    
    bot.send_message(ADMIN_ID, stats_message, parse_mode='Markdown')

@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "⚠️ Admin command only.")
        return
    
    if len(broadcast_users) == 0:
        bot.reply_to(message, "No NYC users available for broadcast.")
        return
    
    msg = bot.send_message(
        ADMIN_ID, 
        f"📤 Send NYC expense alert to {len(broadcast_users)} users:\n\n"
        f"Type your NYC 50% OFF expense deal:"
    )
    bot.register_next_step_handler(msg, process_broadcast_message)

def process_broadcast_message(message):
    if hasattr(message, 'is_broadcast_processed') and message.is_broadcast_processed:
        return
    
    message.is_broadcast_processed = True
    broadcast_text = message.text
    users = list(broadcast_users)
    success_count = 0
    
    status_msg = bot.send_message(ADMIN_ID, f"📤 Sending to {len(users)} NYC users...")
    
    for user_id in users:
        try:
            notification = (
                f"🗽 **NYC EXPENSE ALERT** 🗽\n\n"
                f"{broadcast_text}\n\n"
                f"📍 All NYC Boroughs • 💰 50% OFF\n"
                f"📞 Contact @yrfrnd_spidy now!\n\n"
                f"*Fast Ranking NYC Expense Bot*"
            )
            bot.send_message(user_id, notification)
            success_count += 1
        except Exception:
            pass
    
    bot.edit_message_text(
        f"✅ **NYC Broadcast Complete!**\n\n"
        f"📊 **Results:**\n"
        f"• ✅ Success: {success_count} users\n"
        f"• 📊 Total: {len(users)} users\n\n"
        f"*NYC expense alert delivered!*",
        ADMIN_ID,
        status_msg.message_id
    )

# ===== DEFAULT HANDLER =====
@bot.message_handler(func=lambda message: True)
def all_messages_handler(message):
    user_id = message.from_user.id
    broadcast_users.add(user_id)
    
    if message.text and message.text.lower() in ['hi', 'hello', 'hey', '/start']:
        return
    
    if not message.text.startswith('/'):
        # Check for NYC keywords in message
        message_lower = message.text.lower()
        nyc_keywords = ['nyc', 'new york', 'manhattan', 'brooklyn', 'queens', 'bronx', 'rent', 'bill', 'expense', 'utility', 'conedison']
        
        if any(keyword in message_lower for keyword in nyc_keywords):
            response = (
                "🗽 **NYC EXPENSE HELP DETECTED!**\n\n"
                f"I see you mentioned: '{message.text[:50]}...'\n\n"
                "🎯 **I can help with 50% OFF on:**\n"
                "• NYC Rent • Utilities • Transportation\n"
                "• Medical Bills • Education • Childcare\n"
                "• All NYC expenses\n\n"
                "📍 **All 5 Boroughs Covered**\n"
                "💰 **Guaranteed 50% OFF**\n\n"
                "Click /start or contact @yrfrnd_spidy!"
            )
        else:
            response = (
                "🗽 **NEW YORK EXPENSES BOT**\n\n"
                "🎯 **Get 50% OFF all NYC expenses:**\n"
                "• Rent • Utilities • Transportation\n"
                "• Groceries • Internet • Medical\n"
                "• Education • Childcare • Entertainment\n\n"
                "📍 **Coverage:** All NYC Boroughs\n"
                "💰 **Guaranteed 50% OFF**\n\n"
                "Type /start for all options or contact @yrfrnd_spidy!"
            )
        
        bot.send_message(message.chat.id, response, parse_mode='Markdown')

@app.route('/')
def home():
    return "NYC Expenses Bot - Fast Ranking Active ✅"

@app.route(f'/{TOKEN}', methods=['POST'])
def webhook():
    update = request.get_data().decode("utf-8")
    update_obj = telebot.types.Update.de_json(update)
    bot.process_new_updates([update_obj])
    return "OK", 200

if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Token required")
    
    try:
        bot.remove_webhook()
        render_domain = os.environ.get("RENDER_EXTERNAL_URL")
        
        if render_domain:
            webhook_url = f"{render_domain}/{TOKEN}"
            bot.set_webhook(url=webhook_url)
            print(f"🚀 **NYC EXPENSES BOT - FAST RANKING DEPLOYED!**")
            print(f"🗽 Focus: NYC Expense Reduction")
            print(f"💰 Discount: 50% OFF All Expenses")
            print(f"📍 Coverage: 5 NYC Boroughs")
            print(f"🔍 SEO: {sum(len(v) for v in FAST_RANK_KEYWORDS.values())} Fast-Ranking Keywords")
            print(f"📊 Categories: {len(NYC_WIDE_EXPENSES) + 3} Expense Types")
            print(f"📞 Contact: @yrfrnd_spidy")
            print(f"👑 Admin: {ADMIN_ID}")
        else:
            print("🔧 Running in polling mode")
            
    except Exception as e:
        print(f"⚠️ Webhook setup: {e}")
    
    print("\n" + "="*70)
    print("🚀 **FAST RANKING NYC KEYWORD STRATEGY:**")
    print("="*70)
    print("✅ HIGH VOLUME (100K+ searches): NYC bills, NYC expenses, Manhattan rent")
    print("✅ EMERGENCY INTENT: NYC bill help now, NYC urgent expense assistance")
    print("✅ LOCAL TARGETING: Borough + neighborhood + expense combinations")
    print("✅ LONG-TAIL CONVERSATIONAL: How to reduce NYC bills, NYC budget help")
    print("✅ PROVIDER SPECIFIC: NYC ConEdison, NYC Spectrum, NYC Verizon Fios")
    print("✅ DEMOGRAPHIC: NYC student expenses, NYC family bills, NYC senior help")
    print("="*70)
    print("📈 **EXPECTED RANKING TIMEFRAME:** 2-4 weeks for local NYC searches")
    print("🎯 **TARGET:** Top 3 positions for NYC expense-related keywords")
    print("="*70)
    
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
