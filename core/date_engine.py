DATE_LIBRARY={
'Playful':[('Arcade + casual food','A shared game creates instant banter and removes pressure from constant conversation.','₹500–₹1,500'),('Bowling + dessert','Competitive enough to be fun without turning the date into an interview.','₹700–₹1,800'),('Mini golf + café','Easy movement, playful competition and natural pauses.','₹600–₹1,500'),('Board-game café','Structured activity with lots of room to talk.','₹500–₹1,300')],
'Romantic':[('Intimate dinner + walk','Choose somewhere comfortable to talk, then leave the evening open.','₹900–₹2,500'),('Café + scenic walk','A relaxed route works better than a rigid schedule.','₹400–₹1,200'),('Dessert + city lights','Short, flexible and easy to extend if the energy is good.','₹300–₹900'),('Dinner + live music','Good for atmosphere when the venue still allows conversation.','₹1,000–₹3,000')],
'Low-key':[('Quiet café + bookstore','Low pressure and easy to keep short or extend.','₹300–₹900'),('Coffee + slow walk','Simple enough that the date can breathe.','₹250–₹700'),('Dessert + people-watching','Leaves room for conversation to become the event.','₹250–₹650'),('Picnic + playlist swap','Personal without needing a large budget.','₹200–₹800')],
'Creative':[('Pottery workshop + coffee','A shared task creates conversation without forcing it.','₹800–₹2,000'),('Paint workshop + snack stop','Creative chaos creates memorable moments and jokes.','₹700–₹1,800'),('Art gallery + café','Strong when both people enjoy discussing ideas.','₹300–₹1,200'),('Bookstore challenge + dessert','Choose a book for each other in ten minutes.','₹300–₹1,000')],
'Foodie':[('Food crawl','Try several small stops instead of one long meal.','₹500–₹1,500'),('Coffee tasting + dessert','Shared discovery creates natural topics.','₹400–₹1,000'),('Street-food challenge','Pick three things neither person has tried.','₹300–₹900'),('Chef’s special dinner','Better for a deliberate sit-down evening.','₹1,000–₹3,000')],
'Adventurous':[('Escape room + food','A shared problem creates teamwork and banter.','₹700–₹2,000'),('Activity center + café','Movement gives the date a natural rhythm.','₹700–₹2,000'),('Day trip + local food','Best when you already know each other.','₹1,000–₹3,500'),('Outdoor activity + casual dinner','Balances movement and downtime.','₹800–₹2,500')],
'Conversation-heavy':[('Quiet café + walk','Prioritize venue quality and time to talk.','₹300–₹900'),('Bookstore + coffee','Topic changes happen naturally.','₹300–₹1,000'),('Museum + café','Shared observations create conversation.','₹300–₹1,200'),('Long lunch + short walk','Calmer structure when talking is the main point.','₹500–₹1,500')],
}
SEASONAL_LIBRARY={
'Summer':[('Ice-cream crawl','Two or three small stops beat the heat and keep the talk moving.','₹200–₹600'),('Early-evening lake or park walk','Go after sunset, when it is cooler and unhurried.','₹0–₹300'),('Cold coffee + bookstore','Air conditioning, something to browse and no pressure.','₹300–₹900'),('Water park day','High energy, best once you are comfortable together.','₹900–₹2,500'),('Rooftop dinner after dark','A relaxed evening once the day cools down.','₹900–₹2,500'),('Indoor movie + mango dessert','An easy plan for a very hot afternoon.','₹400–₹1,200')],
'Winter':[('Hot chocolate + evening walk','Warm cups make a slow walk comfortable.','₹200–₹700'),('Street-food trail: gajak and hot jalebi','Seasonal snacks give you plenty to react to.','₹150–₹500'),('Winter-morning heritage walk','Soft sun and old streets leave room to talk.','₹0–₹400'),('Picnic in the afternoon sun','Pack a blanket and stay as long as it is pleasant.','₹200–₹800'),('Bonfire-style dinner','Outdoor seating with a heater or fire, for a cosy evening.','₹900–₹2,500'),('Fair or winter carnival','Rides, stalls and easy things to do together.','₹300–₹1,200')],
'Monsoon':[('Chai and pakoras by a window','Watch the rain and let the conversation wander.','₹150–₹500'),('Indoor pottery session','A shared task that does not care about the weather.','₹800–₹2,000'),('Board-game café','Dry, relaxed and easy to extend.','₹400–₹1,300'),('Museum or gallery afternoon','Indoor, unhurried and full of things to discuss.','₹100–₹600'),('Cooking a meal together','Good for couples who are already comfortable.','₹300–₹1,000')],
}
BUDGET_CAPS={'Under ₹500':500,'₹500–₹1,000':1000,'₹1,000–₹2,000':2000,'₹2,000–₹4,000':4000,'₹4,000+':None}
def starting_price(price):
    return int(price.split('–')[0].replace('₹','').replace(',',''))
def fits(idea,budget):
    cap=BUDGET_CAPS.get(budget)
    if cap is None:return True
    low=starting_price(idea[2])
    return low<cap if budget=='Under ₹500' else low<=cap
def build_plan(vibe,energy,season='Any season',budget=None):
    if season in SEASONAL_LIBRARY:
        return [x for x in SEASONAL_LIBRARY[season] if fits(x,budget) and (energy>3 or 'water park' not in x[0].lower())][:6]
    ideas=list(DATE_LIBRARY.get(vibe,DATE_LIBRARY['Playful']))
    if energy<=3:
        q=[x for x in ideas if not any(w in x[0].lower() for w in ['bowling','arcade','escape','activity','mini golf'])]
        if q:ideas=q
    if energy>=8:
        a=[x for x in ideas if any(w in x[0].lower() for w in ['bowling','arcade','escape','activity','mini golf'])]
        if a:ideas=a+[x for x in ideas if x not in a]
    ideas=[x for x in ideas if fits(x,budget)]
    if len(ideas)<3:
        extra=[x for group in DATE_LIBRARY.values() for x in group if fits(x,budget) and x not in ideas]
        ideas+=extra[:3-len(ideas)]
    return ideas[:4]
