"""Lesson content: Conditionals 0-3 + Business, Logistics & Transport vocabulary (B1+, 60 min)."""

TITLE = "If the Goods Arrive on Time..."
SUBTITLE = "Conditionals 0, 1, 2, 3 in Business, Logistics & Transport"
LEVEL = "Adults · B1+ · 60 minutes"

AGENDA = [
    ("0–4", "Warm-up: what can go wrong in logistics?"),
    ("4–13", "Vocabulary: moving goods, documents & problems"),
    ("13–17", "Reading: an email about a delayed consignment"),
    ("17–30", "Grammar: zero, first, second & third conditionals"),
    ("30–38", "Controlled practice"),
    ("38–48", "Speaking: case study “Crisis at the Port”"),
    ("48–58", "Final test"),
    ("58–60", "Wrap-up & homework"),
]

OBJECTIVES = [
    "use **zero, first, second and third conditionals** to talk about rules, plans, hypotheses and past mistakes",
    "use **20 key words** for logistics and freight transport",
    "use **unless, as long as, provided that** in negotiations",
    "discuss a supply-chain problem and propose solutions",
]

WARMUP = [
    "What can go wrong when goods travel from a factory in Asia to a shop in Europe?",
    "Have you or your company ever had a delivery problem? What happened?",
    "What would happen if all trucks in your country stopped for one week?",
]

# (English, Russian equivalent, English meaning)
VOCAB_1 = [
    ("freight", "груз; фрахт", "goods transported in bulk by truck, train, ship or plane"),
    ("shipment / consignment", "отправка / партия груза", "a quantity of goods sent together"),
    ("carrier", "перевозчик", "a company that physically transports the goods"),
    ("freight forwarder", "экспедитор", "a company that organises transport for the shipper"),
    ("haulier (BrE) / trucker (AmE)", "автоперевозчик", "a road transport company"),
    ("warehouse", "склад", "a large building where goods are stored"),
    ("inventory / stock", "запасы / складской запас", "the goods a company keeps available"),
    ("lead time", "срок поставки", "the time between placing an order and receiving it"),
    ("dispatch (v / n)", "отгрузить / отгрузка", "to send goods to a customer"),
    ("track (a shipment)", "отслеживать (груз)", "to follow where the goods are"),
]

VOCAB_2 = [
    ("bill of lading (B/L)", "коносамент", "carrier document confirming receipt of the goods"),
    ("customs clearance", "таможенное оформление", "official permission to import or export goods"),
    ("Incoterms (EXW, FOB, DAP…)", "Инкотермс", "international rules: who pays and who takes the risk"),
    ("supply chain", "цепочка поставок", "the whole network from supplier to final customer"),
    ("last-mile delivery", "доставка «последней мили»", "the final step: delivery to the customer’s door"),
    ("bottleneck", "узкое место", "a point where the flow of goods slows down"),
    ("backlog", "накопленные заказы", "orders or work waiting to be processed"),
    ("surcharge", "надбавка, доплата", "an extra charge, e.g. a fuel surcharge"),
    ("pallet", "паллета, поддон", "a flat wooden base for stacking and moving goods"),
    ("container / TEU", "контейнер / ДФЭ", "a standard steel box; TEU = twenty-foot equivalent unit"),
]

COLLOC_LEFT = ["clear", "place", "meet", "track", "negotiate", "reduce", "cause", "issue"]
COLLOC_RIGHT = [
    "a deadline", "freight rates", "goods through customs", "a bill of lading",
    "a delay", "an order", "lead time", "a shipment",
]
COLLOC_KEY = "1 c · 2 f · 3 a · 4 h · 5 b · 6 g · 7 e · 8 d"
COLLOC_RU = {
    "clear": "провести товар через таможню",
    "place": "разместить заказ",
    "meet": "уложиться в срок",
    "track": "отслеживать груз",
    "negotiate": "согласовать тарифы",
    "reduce": "сократить срок поставки",
    "cause": "вызвать задержку",
    "issue": "выписать коносамент",
}

EMAIL = [
    "**Subject:** Re: Delayed consignment to Hamburg",
    "Hi Anna,",
    "Thanks for your patience. Our container is still at the port because the customs documents "
    "were incomplete. **If the bill of lading had included the correct HS code, customs would have "
    "cleared the goods last Friday.**",
    "The good news: **if we send the corrected documents today, the container will be released by "
    "Wednesday.** As you know, **if a container stays at the terminal for more than five days, the "
    "port charges a storage fee** — so we need to act quickly.",
    "Looking ahead, I think we should review our process. **If we had a dedicated customs broker, "
    "we wouldn’t face these delays so often.**",
    "Best regards,  Mark Taylor, Logistics Manager",
]
EMAIL_TASKS = [
    "Why is the container still at the port?",
    "Find four sentences with **if**. Which one is about…",
    "  a) a general rule / fact?",
    "  b) a real possibility in the future?",
    "  c) an imaginary present situation?",
    "  d) a past situation we can’t change?",
]
EMAIL_KEY = (
    "a) storage fee (zero) · b) corrected documents (first) · "
    "c) customs broker (second) · d) bill of lading (third)"
)

OVERVIEW = [
    ("Type", "If-clause", "Main clause", "Use", "Example"),
    ("Zero", "present simple", "present simple", "facts, rules, procedures",
     "If goods aren’t declared, customs holds them."),
    ("First", "present simple", "will / can / may + V", "real future possibility",
     "If we pay extra, the carrier will deliver on Saturday."),
    ("Second", "past simple", "would / could / might + V", "unreal or unlikely present / future",
     "If we had more trucks, we would deliver faster."),
    ("Third", "past perfect", "would / could / might have + V3", "unreal past: regrets, analysis",
     "If we had booked earlier, we would have saved money."),
]

ZERO = {
    "form": "If / When + present simple,  present simple",
    "use": ["things that are always true", "company rules and procedures (SOPs)",
            "if = when = every time"],
    "examples": [
        "If a pallet weighs over 1,000 kg, we use a forklift.",
        "When goods arrive at the warehouse, staff scan every barcode.",
        "If the temperature in a reefer container rises above 8°C, the system sends an alert.",
    ],
    "tip": "Ask yourself: is it true every time? → zero conditional.",
}

FIRST = {
    "form": "If + present simple,  will / can / may / should + V  (or imperative)",
    "use": ["real and possible future situations", "plans, warnings, promises, offers"],
    "examples": [
        "If the ship leaves on time, the goods will arrive on 15 May.",
        "If you need a quote, call our sales team.",
        "**Unless** we receive payment by Friday, we won’t dispatch the order.  (unless = if not)",
        "**As long as / Provided that** the goods are packed properly, the carrier will accept liability.",
    ],
    "tip": "Wrong: If the truck **will arrive** late…   →   Right: If the truck **arrives** late…",
}

SECOND = {
    "form": "If + past simple,  would / could / might + V",
    "use": ["imaginary or unlikely situations (now / future)", "polite proposals in negotiations",
            "advice: If I were you…"],
    "examples": [
        "If we had our own fleet, we wouldn’t depend on carriers.",
        "If fuel prices fell, freight rates would go down.",
        "If you ordered 20 containers a month, we could offer a 7% discount.",
        "If I were you, I would use rail freight for this route.",
    ],
    "tip": "If I / he / it **were** — correct and formal;  **was** — informal speech.",
}

THIRD = {
    "form": "If + past perfect,  would / could / might have + V3",
    "use": ["imaginary past: it didn’t happen", "analysing mistakes, regrets, post-mortems"],
    "examples": [
        "If we had checked the documents, the container wouldn’t have been held at customs.",
        "If the driver had taken the other route, he could have avoided the traffic jam.",
        "We might have lost the client if we hadn’t delivered on time.",
    ],
    "tip": "In speech:  If we’d known (= had), we’d have (= would) acted earlier.",
}

COMPARE = [
    ("If the dock workers go on strike, we’ll use another port.",
     "Is a strike possible?", "Yes — it’s a real possibility. (1st)"),
    ("If the dock workers went on strike, we’d use another port.",
     "Do we expect a strike?", "Not really — it’s unlikely / imaginary. (2nd)"),
    ("If the dock workers had gone on strike, we’d have used another port.",
     "Did they go on strike?", "No — it’s the imaginary past. (3rd)"),
]

PRACTICE_1 = [
    "If you ______ (not / label) the boxes correctly, the warehouse system rejects them.",
    "If the shipment ______ (arrive) before noon, we ______ (dispatch) it the same day.",
    "If we ______ (have) a bigger warehouse, we ______ (not / need) to rent extra space.",
    "If the carrier ______ (inform) us about the delay, we ______ (warn) the client.",
    "Unless you ______ (send) the payment today, we ______ (not / release) the goods.",
    "When the temperature ______ (drop) below zero, the trucks ______ (need) special equipment.",
    "If I ______ (be) you, I ______ (choose) rail freight — it’s cheaper and greener.",
    "The goods ______ (not / be) damaged if the forwarder ______ (use) better packaging.",
]
PRACTICE_1_KEY = [
    "don’t label (0)", "arrives, will dispatch (1)", "had, wouldn’t need (2)",
    "had informed, would have warned (3)", "send, won’t release (1)", "drops, need (0)",
    "were, would choose (2)", "wouldn’t have been, had used (3)",
]

PRACTICE_2 = [
    "If the truck will be late, we will call you.",
    "If we would have more drivers, we could deliver at weekends.",
    "If they had booked the container earlier, they would save money.",
    "If you will order before 2 p.m., we ship the same day.",
    "Unless you don’t sign the delivery note, the driver won’t leave the goods.",
    "If I was the manager, I would changed the supplier.",
]
PRACTICE_2_KEY = [
    "If the truck **is** late, we will call you.",
    "If we **had** more drivers, we could deliver at weekends.",
    "…they **would have saved** money.",
    "If you **order** before 2 p.m., we ship the same day.",
    "**Unless you sign** the delivery note, … (or: If you don’t sign…)",
    "If I **were** the manager, I would **change** the supplier.",
]

CASE_SITUATION = (
    "Your company, **EuroParts Ltd**, imports car parts from Shanghai. 12 containers are stuck in "
    "**Rotterdam** because of a dock workers’ strike. Your main client, a car factory, will stop its "
    "production line in **5 days** without the parts. Last month the risk manager suggested using two "
    "ports, but nobody listened."
)
CASE_OPTIONS = [
    "Air freight: 2 days, 5× the cost",
    "Reroute to Antwerp + rail: 4 days, +40% cost",
    "Wait for the strike to end: unknown",
    "Buy parts from a local supplier: 1 day, +60% price",
]
CASE_TASKS = [
    ("3rd", "What went wrong?", "If we had…, we wouldn’t have…"),
    ("1st", "What are the options now?", "If we choose air freight, we’ll…"),
    ("2nd", "What would the ideal solution be?", "If we had unlimited budget, we’d…"),
    ("0", "Write 3 new company rules.", "If a port is closed, the team immediately…"),
]

TEST_A = [
    ("If you ___ goods without a licence, customs confiscates them.", ["import", "will import", "imported"], 0),
    ("If the ship ___ on time, we’ll unload it tomorrow.", ["will arrive", "arrives", "arrived"], 1),
    ("If we ___ our own warehouse, we wouldn’t pay rent.", ["have", "had", "would have"], 1),
    ("If the driver had followed the GPS, he ___ lost.", ["wouldn’t get", "won’t get", "wouldn’t have got"], 2),
    ("We won’t sign the contract ___ they lower the price.", ["if", "unless", "as long as"], 1),
    ("If I ___ you, I’d use a freight forwarder.", ["am", "were", "would be"], 1),
    ("If the goods ___ insured, we would have received compensation.", ["were", "had been", "have been"], 1),
    ("The order will be ready by Monday ___ the supplier delivers on time.", ["unless", "provided that", "in case"], 1),
    ("If freight rates ___ by 20%, many clients would switch to rail.", ["rose", "rise", "had risen"], 0),
    ("When the warehouse ___ an order, the system ___ an invoice.",
     ["receives / issues", "will receive / issues", "received / would issue"], 0),
]

TEST_B_BOX = ["carrier", "lead time", "surcharge", "backlog", "customs clearance",
              "warehouse", "bill of lading", "bottleneck", "consignment", "last-mile delivery"]
TEST_B = [
    ("The ______ is the document the shipping line issues when it receives the goods.", "bill of lading", "коносамент"),
    ("Because of rising fuel prices, the airline added a 12% fuel ______.", "surcharge", "надбавка"),
    ("The ______ for this product is six weeks, so order early.", "lead time", "срок поставки"),
    ("After the holidays we had a ______ of 300 unprocessed orders.", "backlog", "накопленные заказы"),
    ("Without the right documents, ______ can take several days.", "customs clearance", "таможенное оформление"),
    ("Narrow streets in the city centre make ______ slow and expensive.", "last-mile delivery", "доставка «последней мили»"),
    ("The ______ arrived in perfect condition: 40 pallets of electronics.", "consignment", "партия груза"),
    ("The packing area is a ______: everything slows down there.", "bottleneck", "узкое место"),
    ("We store spare parts in a ______ near the airport.", "warehouse", "склад"),
    ("We chose DHL as our ______ for all express shipments.", "carrier", "перевозчик"),
]

SCALE = [
    ("18–20", "Excellent — ready for B2 tasks"),
    ("14–17", "Good — review your mistakes"),
    ("10–13", "Satisfactory — redo the extra exercises"),
    ("0–9", "Review the grammar slides and vocabulary"),
]

EX_A_LEFT = [
    "If a parcel weighs more than 30 kg,",
    "If we receive your order today,",
    "If we used electric trucks,",
    "If the forwarder had checked the Incoterms,",
    "Unless the client confirms the address,",
    "If I were the CEO,",
    "If the warehouse hadn’t been so full,",
    "When goods arrive damaged,",
]
EX_A_RIGHT = [
    "we’ll deliver it on Thursday.",
    "there wouldn’t have been confusion about insurance.",
    "the customer writes a note on the delivery note.",
    "the courier charges extra.",
    "I’d invest in warehouse automation.",
    "we would cut our CO₂ emissions.",
    "we could have accepted the extra order.",
    "the driver won’t be able to deliver.",
]
EX_A_KEY = "1 d · 2 a · 3 f · 4 b · 5 h · 6 e · 7 g · 8 c"

EX_B = [
    ("We didn’t book the truck in advance, so we paid a surcharge.", "If we…",
     "If we had booked the truck in advance, we wouldn’t have paid a surcharge."),
    ("We don’t have a warehouse in Poland, so delivery to Warsaw takes 4 days.", "If we…",
     "If we had a warehouse in Poland, delivery to Warsaw wouldn’t take 4 days."),
    ("The supplier was late, so the production line stopped.", "If the supplier…",
     "If the supplier hadn’t been late, the production line wouldn’t have stopped."),
    ("Pay the invoice or we won’t release the goods.", "Unless…",
     "Unless you pay the invoice, we won’t release the goods."),
    ("The forwarder doesn’t speak Chinese, so negotiations are difficult.", "If the forwarder…",
     "If the forwarder spoke Chinese, negotiations would be easier."),
    ("The ship may arrive early. In that case we’ll unload it at night.", "If the ship…",
     "If the ship arrives early, we’ll unload it at night."),
]

EX_C_OPTIONS = "unless · as long as · provided that · as soon as · when"
EX_C = [
    ("We’ll call you ______ the truck leaves the warehouse.", "as soon as"),
    ("______ the goods are properly packed, the carrier accepts full liability.", "Provided that / As long as"),
    ("The goods won’t be released ______ the import duty is paid.", "unless"),
    ("You can use our loading dock ______ you return the key by 6 p.m.", "as long as / provided that"),
    ("______ we find a new supplier, we’ll have to stop production.", "Unless"),
    ("______ a delivery is late, the system automatically informs the customer.", "When"),
]

EX_D = [
    "You are a logistics manager. Write an email (100–120 words) to a client about a delayed shipment.",
    "Explain the cause — **third conditional**",
    "Describe the next steps — **first conditional**",
    "Make a proposal for the future — **second conditional**",
    "Mention a company rule — **zero conditional**",
    "Use at least **5 words** from today’s vocabulary.",
]

EXIT_TICKET = [
    "If I worked in logistics, I would…",
    "If I had known this grammar earlier, I…",
    "If I practise conditionals this week, I…",
]
