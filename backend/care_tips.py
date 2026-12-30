"""Plant names, diagnosis translations, short descriptions, and treatment tips.

Keys match CLASS_NAMES in backend/app.py (PlantVillage 38-class MobileNetV2 model).
"""

HEALTHY_DESCRIPTION_EN = (
    "The leaf appears healthy with normal green color and no visible spots, lesions, or fungal growth."
)

HEALTHY_DESCRIPTION_TA = (
    "இலை சாதாரண பச்சை நிறத்துடன் ஆரோக்கியமாக உள்ளது; புள்ளிகள், கருகல் அல்லது பூஞ்சை அறிகுறிகள் இல்லை."
)

HEALTHY_TIPS_EN = [
    "Continue regular watering early in the morning and avoid wetting foliage unnecessarily.",
    "Monitor the crop weekly for early signs of spots, curling, or pests.",
    "Maintain balanced soil nutrition, spacing, and good airflow around the plants.",
]

HEALTHY_TIPS_TA = [
    "காலை நேரத்தில் சீராக நீர்ப்பாசனம் செய்யுங்கள்; இலைகள் தேவையின்றி நனையாமல் பார்த்துக்கொள்ளுங்கள்.",
    "புள்ளிகள், இலை சுருட்டுதல் அல்லது பூச்சித் தாக்குதலுக்கான ஆரம்ப அறிகுறிகளை வாரந்தோறும் கண்காணிக்கவும்.",
    "சமச்சீர் உரமிடுதல், போதிய இடைவெளி மற்றும் நல்ல காற்றோட்டத்தைப் பராமரிக்கவும்.",
]

PLANT_NAMES_TA = {
    "Apple": "ஆப்பிள்",
    "Blueberry": "ப்ளூபெர்ரி",
    "Cherry (including sour)": "செர்ரி",
    "Corn (maize)": "மக்காச்சோளம்",
    "Grape": "திராட்சை",
    "Orange": "ஆரஞ்சு",
    "Peach": "பீச்",
    "Pepper, bell": "குடைமிளகாய்",
    "Potato": "உருளைக்கிழங்கு",
    "Raspberry": "ராஸ்பெர்ரி",
    "Soybean": "சோயாபீன்",
    "Squash": "ஸ்குவாஷ்",
    "Strawberry": "ஸ்ட்ராபெர்ரி",
    "Tomato": "தக்காளி",
}

DISEASE_INFO = {
    "Apple___Apple_scab": {
        "diagnosis_ta": "ஆப்பிள் இலைச்சிரங்கு",
        "description_en": "A fungal infection causing olive-green to dark brown scabby spots on leaves and fruit.",
        "description_ta": "இலைகள் மற்றும் பழங்களில் ஆலிவ் பச்சை முதல் அடர் பழுப்பு நிற சிரங்குப் புள்ளிகளை ஏற்படுத்தும் பூஞ்சை நோய்.",
        "tips_en": [
            "Remove and dispose of fallen infected leaves to reduce fungal spores.",
            "Prune dense branches to improve sunlight and airflow through the canopy.",
            "Consult a local agricultural officer about timely preventive fungicide sprays.",
        ],
        "tips_ta": [
            "பூஞ்சை வித்துக்கள் பரவாமல் தடுக்க கீழே விழுந்த நோயுற்ற இலைகளை அகற்றி அழிக்கவும்.",
            "சூரிய ஒளியும் காற்றோட்டமும் கிடைக்க அடர்த்தியான கிளைகளைக் கவாத்து செய்யவும்.",
            "உரிய நேரத்தில் பூஞ்சைக் கொல்லி தெளிப்பு குறித்து வேளாண் அதிகாரியை அணுகவும்.",
        ],
    },
    "Apple___Black_rot": {
        "diagnosis_ta": "கருப்பு அழுகல்",
        "description_en": "A fungal disease producing brown leaf spots with purple borders, twig cankers, and blackened rotting fruit.",
        "description_ta": "ஊதா விளிம்புகளுடன் கூடிய பழுப்பு இலைப் புள்ளிகள், கிளைப் புண்கள் மற்றும் பழ அழுகலை ஏற்படுத்தும் பூஞ்சை நோய்.",
        "tips_en": [
            "Prune out dead twigs, cankers, and mummified fruits away from healthy tissue.",
            "Avoid injuring bark and fruit during fieldwork to prevent infection entry.",
            "Follow a recommended orchard sanitation and fungicide schedule.",
        ],
        "tips_ta": [
            "உலர்ந்த கிளைகள், புண்கள் மற்றும் அழுகிய பழங்களை வெட்டி அப்புறப்படுத்தவும்.",
            "தொற்று ஏற்படாமல் இருக்க மரப்பட்டை மற்றும் பழங்களில் காயம் ஏற்படுவதைத் தவிர்க்கவும்.",
            "பரிந்துரைக்கப்பட்ட தோட்டத் தூய்மை மற்றும் பூஞ்சைக் கொல்லி அட்டவணையைப் பின்பற்றவும்.",
        ],
    },
    "Apple___Cedar_apple_rust": {
        "diagnosis_ta": "சிடார்-ஆப்பிள் துரு நோய்",
        "description_en": "A rust fungus causing bright yellow-orange spots on upper leaf surfaces, often linked to nearby cedar/juniper trees.",
        "description_ta": "இலைகளின் மேற்பரப்பில் மஞ்சள்-ஆரஞ்சு நிற துருப் புள்ளிகளை உருவாக்கும் பூஞ்சை நோய்.",
        "tips_en": [
            "Remove nearby juniper/cedar hosts where practical to break the disease cycle.",
            "Remove heavily spotted leaves to reduce further spread.",
            "Consider rust-resistant varieties and preventive sprays during spring growth.",
        ],
        "tips_ta": [
            "நோய் சுழற்சியைத் தடுக்க அருகிலுள்ள சிடார்/ஜூனிபர் செடிகளை இயன்றவரை அகற்றவும்.",
            "அதிக புள்ளிகள் கொண்ட இலைகளை அகற்றி பரவலைக் குறைக்கவும்.",
            "துரு நோய் எதிர்ப்பு வகைகளைத் தேர்வு செய்து முன்கூட்டியே பாதுகாப்பு மருந்து தெளிக்கவும்.",
        ],
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "diagnosis_ta": "தூள் பூஞ்சை நோய்",
        "description_en": "A fungal disease leaving a white powdery coating on young leaves and shoots, causing curling and stunted growth.",
        "description_ta": "இளம் இலைகள் மற்றும் தளிர்களில் வெள்ளை தூள் போன்ற பூஞ்சைப் படலத்தை உருவாக்கி இலை சுருள வைக்கும் நோய்.",
        "tips_en": [
            "Prune crowded shoots to increase air circulation and reduce humidity.",
            "Avoid excess nitrogen fertilizer that encourages soft, susceptible growth.",
            "Use recommended sulfur or biological fungicide treatments if spread increases.",
        ],
        "tips_ta": [
            "காற்றோட்டம் அதிகரிக்கவும் ஈரப்பதம் குறையவும் நெருக்கமான கிளைகளைக் கவாத்து செய்யவும்.",
            "அதிக நைட்ரஜன் உரத்தைத் தவிர்க்கவும்; இது நோய்க்கு எளிதில் உட்படும் இலைகளை வளர்க்கும்.",
            "பரவல் அதிகரித்தால் பரிந்துரைக்கப்பட்ட கந்தக அல்லது உயிரியல் பூஞ்சைக் கொல்லியைப் பயன்படுத்தவும்.",
        ],
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "diagnosis_ta": "சாம்பல் இலைப் புள்ளி நோய்",
        "description_en": "A fungal disease creating narrow, rectangular gray-to-tan lesions between leaf veins that reduce yield.",
        "description_ta": "இலை நரம்புகளுக்கு இடையே நீள்சதுர சாம்பல்-பழுப்புப் புள்ளிகளை உருவாக்கி மகசூலைக் குறைக்கும் பூஞ்சை நோய்.",
        "tips_en": [
            "Rotate maize with non-host crops (such as legumes) to cut spore buildup.",
            "Manage crop residue after harvest to reduce overwintering fungus.",
            "Choose resistant hybrids and consult an agronomist if lesions spread rapidly.",
        ],
        "tips_ta": [
            "பூஞ்சை அதிகரிப்பைக் குறைக்க பயறு வகைகள் போன்ற மாற்றுப் பயிர்களுடன் பயிர் சுழற்சி செய்யவும்.",
            "அறுவடைக்குப் பிறகு பயிர்க் கழிவுகளை முறையாக அகற்றவும் அல்லது அழிக்கவும்.",
            "நோய் எதிர்ப்பு ரகங்களைப் பயன்படுத்தவும்; புள்ளிகள் வேகமாகப் பரவினால் வேளாண் நிபுணரை அணுகவும்.",
        ],
    },
    "Corn_(maize)___Common_rust": {
        "diagnosis_ta": "பொதுவான துரு நோய்",
        "description_en": "A fungal disease forming small cinnamon-brown raised pustules on both sides of maize leaves.",
        "description_ta": "மக்காச்சோள இலைகளின் இருபுறமும் சிறிய பழுப்பு நிற துரு கொப்புளங்களை உருவாக்கும் பூஞ்சை நோய்.",
        "tips_en": [
            "Inspect young leaves regularly, especially during cool, humid weather.",
            "Plant rust-resistant maize hybrids for future seasons.",
            "Seek local guidance on fungicide use if pustules cover a large leaf area.",
        ],
        "tips_ta": [
            "குளிர் மற்றும் ஈரப்பதமான காலநிலையில் இளம் இலைகளைத் தொடர்ந்து கண்காணிக்கவும்.",
            "அடுத்த பருவத்திற்கு துரு நோய் எதிர்ப்பு மக்காச்சோள ரகங்களைத் தேர்ந்தெடுக்கவும்.",
            "துரு புள்ளிகள் அதிகமாகப் பரவினால் பூஞ்சைக் கொல்லி தெளிப்புக்கு வேளாண் ஆலோசனை பெறவும்.",
        ],
    },
    "Corn_(maize)___Northern_leaf_blight": {
        "diagnosis_ta": "வடக்கு இலைக் கருகல்",
        "description_en": "A fungal blight causing long, cigar-shaped gray-green or tan lesions on maize leaves.",
        "description_ta": "மக்காச்சோள இலைகளில் நீண்ட சுருட்டு வடிவ சாம்பல்-பச்சை அல்லது பழுப்புக் கருகல் புள்ளிகளை உருவாக்கும் நோய்.",
        "tips_en": [
            "Rotate crops and clear infected corn debris after harvest.",
            "Maintain proper plant spacing so leaves dry faster after dew or rain.",
            "Apply recommended fungicide if infection starts early near tasseling.",
        ],
        "tips_ta": [
            "பயிர் சுழற்சி செய்து அறுவடைக்குப் பிறகு நோயுற்ற கழிவுகளை அகற்றவும்.",
            "பனி அல்லது மழைக்குப் பிறகு இலைகள் விரைவில் உலர போதிய இடைவெளி விடவும்.",
            "பூக்கும் பருவத்திற்கு முன்பே நோய் தோன்றினால் பரிந்துரைக்கப்பட்ட பூஞ்சைக் கொல்லியைப் பயன்படுத்தவும்.",
        ],
    },
    "Grape___Black_rot": {
        "diagnosis_ta": "கருப்பு அழுகல்",
        "description_en": "A serious fungal disease producing tan leaf spots with dark borders and shriveled black mummified grapes.",
        "description_ta": "கருப்பு விளிம்புடன் கூடிய பழுப்பு இலைப் புள்ளிகள் மற்றும் பழங்கள் கருப்பாகச் சுருங்கி அழுகச் செய்யும் பூஞ்சை நோய்.",
        "tips_en": [
            "Remove dried mummified berries and infected canes from the vineyard.",
            "Train and prune vines for strong sunlight penetration and airflow.",
            "Follow a local preventive fungicide schedule from early shoot growth.",
        ],
        "tips_ta": [
            "காய்ந்த கருப்பு பழங்கள் மற்றும் நோயுற்ற கொடிகளைத் தோட்டத்திலிருந்து அகற்றவும்.",
            "சூரிய ஒளியும் காற்றோட்டமும் கிடைக்க கொடிகளை முறையாகக் கவாத்து செய்யவும்.",
            "புதிய தளிர் தொடங்கும் போதிலிருந்தே பரிந்துரைக்கப்பட்ட பூஞ்சைக் கொல்லி அட்டவணையைப் பின்பற்றவும்.",
        ],
    },
    "Grape___Esca_(Black_measles)": {
        "diagnosis_ta": "எஸ்கா (கருப்புத் தட்டம்மை நோய்)",
        "description_en": "A wood-infecting fungal complex causing tiger-stripe discoloration on leaves and dark spotting on berries.",
        "description_ta": "இலைகளில் புலி-வரி நிறமாற்றம் மற்றும் திராட்சை பழங்களில் கருப்புப் புள்ளிகளை உருவாக்கும் பூஞ்சை நோய்.",
        "tips_en": [
            "Avoid pruning during wet weather and protect large pruning wounds.",
            "Remove severely affected dead wood and destroy it outside the vineyard.",
            "Reduce vine stress through balanced irrigation and nutrition.",
        ],
        "tips_ta": [
            "மழைக்காலத்தில் கவாத்து செய்வதைத் தவிர்த்து, பெரிய வெட்டுக் காயங்களைப் பாதுகாக்கவும்.",
            "கடுமையாகப் பாதிக்கப்பட்ட உலர்ந்த மரப் பகுதிகளை அகற்றி வெளியே அழிக்கவும்.",
            "சமச்சீர் நீர்ப்பாசனம் மற்றும் உரமிடுதல் மூலம் கொடிகளுக்கு ஏற்படும் அழுத்தத்தைக் குறைக்கவும்.",
        ],
    },
    "Grape___Leaf_blight_(Isariopsis_leaf_spot)": {
        "diagnosis_ta": "திராட்சை இலைக் கருகல் (இலைப் புள்ளி)",
        "description_en": "A fungal leaf spot producing irregular dark brown lesions that can lead to premature leaf drop.",
        "description_ta": "ஒழுங்கற்ற அடர் பழுப்பு இலைப் புள்ளிகளை உருவாக்கி இலைகள் முன்கூட்டியே உதிரச் செய்யும் பூஞ்சை நோய்.",
        "tips_en": [
            "Collect and remove severely spotted leaves to limit spore spread.",
            "Improve airflow around the canopy and avoid overhead watering.",
            "Consult a horticulture expert for approved copper or organic fungicides.",
        ],
        "tips_ta": [
            "அதிக புள்ளிகள் உள்ள இலைகளைச் சேகரித்து அகற்றவும்.",
            "காற்றோட்டத்தை மேம்படுத்தி மேலிருந்து நீர் தெளிப்பதைத் தவிர்க்கவும்.",
            "பரிந்துரைக்கப்பட்ட செம்பு அல்லது இயற்கை பூஞ்சைக் கொல்லி குறித்து தோட்டக்கலை நிபுணரை அணுகவும்.",
        ],
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "diagnosis_ta": "சிட்ரஸ் பசுமை நோய் (ஹுவாங்லாங்பிங்)",
        "description_en": "A severe bacterial disease spread by citrus psyllids, causing blotchy yellowing leaves and misshapen bitter fruit.",
        "description_ta": "சிட்ரஸ் சில்லிட் பூச்சிகளால் பரவும் கடுமையான பாக்டீரியா நோய்; இலை மஞ்சளாதல் மற்றும் காய்கள் சிதைவடைதலை ஏற்படுத்தும்.",
        "tips_en": [
            "Isolate suspected trees and contact an agricultural extension officer immediately (there is no known cure).",
            "Control Asian citrus psyllid insects that spread the disease between trees.",
            "Use only certified disease-free nursery saplings for replanting.",
        ],
        "tips_ta": [
            "சந்தேகத்திற்குரிய மரங்களைத் தனிமைப்படுத்தி உடனடியாக வேளாண் அதிகாரியைத் தொடர்பு கொள்ளவும் (இதற்கு முழு குணமாக்கும் மருந்து இல்லை).",
            "நோயைப் பரப்பும் சிட்ரஸ் சில்லிட் பூச்சிகளைக் கட்டுப்படுத்தவும்.",
            "புதிய நடவுக்குச் சான்றளிக்கப்பட்ட நோயற்ற கன்றுகளை மட்டுமே பயன்படுத்தவும்.",
        ],
    },
    "Peach___Bacterial_spot": {
        "diagnosis_ta": "பாக்டீரியா இலைப் புள்ளி",
        "description_en": "A bacterial infection causing dark angular leaf spots that may drop out, leaving small holes and fruit blemishes.",
        "description_ta": "இலைகளில் கருப்புப் புள்ளிகளையும் சிறிய துளைகளையும் உருவாக்கும் பாக்டீரியா தொற்று.",
        "tips_en": [
            "Avoid working around wet trees to prevent bacterial spread.",
            "Prune to improve airflow and remove severely affected twigs.",
            "Use windbreaks and ask a local specialist about copper-based preventive sprays.",
        ],
        "tips_ta": [
            "பாக்டீரியா பரவலைத் தடுக்க இலைகள் ஈரமாக இருக்கும்போது மரங்களில் வேலை செய்வதைத் தவிர்க்கவும்.",
            "காற்றோட்டம் கிடைக்கக் கவாத்து செய்து பாதிக்கப்பட்ட கிளைகளை அகற்றவும்.",
            "காற்றுத் தடுப்பு அமைத்து செம்பு அடிப்படையிலான தடுப்பு தெளிப்பு குறித்து நிபுணரிடம் ஆலோசிக்கவும்.",
        ],
    },
    "Pepper,_bell___Bacterial_spot": {
        "diagnosis_ta": "பாக்டீரியா இலைப் புள்ளி",
        "description_en": "A bacterial disease causing water-soaked spots that turn brown with yellow halos, leading to leaf drop.",
        "description_ta": "நீர் கோர்த்த புள்ளிகள் மஞ்சள் வளையத்துடன் பழுப்பு நிறமாக மாறி இலைகள் உதிரச் செய்யும் பாக்டீரியா நோய்.",
        "tips_en": [
            "Remove infected leaves and avoid overhead irrigation that splashes water.",
            "Disinfect pruning tools and avoid touching healthy plants right after infected ones.",
            "Rotate crops for 2–3 years and use certified disease-free seeds.",
        ],
        "tips_ta": [
            "நோயுற்ற இலைகளை அகற்றி, நீர் தெறிக்கும் மேலிருந்து நீர்ப்பாசனத்தைத் தவிர்க்கவும்.",
            "கவாத்து கருவிகளைக் கிருமிநாசினி கொண்டு சுத்தம் செய்யவும்.",
            "2–3 ஆண்டுகளுக்கு பயிர் சுழற்சி செய்து சான்றளிக்கப்பட்ட விதைகளைப் பயன்படுத்தவும்.",
        ],
    },
    "Potato___Early_blight": {
        "diagnosis_ta": "ஆரம்ப இலைக் கருகல்",
        "description_en": "A fungal disease producing dark brown spots with concentric rings on older leaves first.",
        "description_ta": "முதலில் பழைய இலைகளில் வட்ட வளையங்களுடன் கூடிய அடர் பழுப்புப் புள்ளிகளை உருவாக்கும் பூஞ்சை நோய்.",
        "tips_en": [
            "Remove heavily spotted lower leaves to slow fungal spread.",
            "Water at the soil base and keep plants well fed with balanced nutrients.",
            "Rotate potatoes with non-solanaceous crops and apply approved fungicide if needed.",
        ],
        "tips_ta": [
            "பூஞ்சை பரவலைக் குறைக்க அதிக புள்ளிகள் உள்ள கீழ் இலைகளை அகற்றவும்.",
            "வேர்ப்பகுதியில் நீர் பாய்ச்சி சமச்சீர் ஊட்டச்சத்து வழங்கவும்.",
            "மாற்றுப் பயிர்களுடன் பயிர் சுழற்சி செய்து தேவையெனில் பரிந்துரைக்கப்பட்ட பூஞ்சைக் கொல்லியைப் பயன்படுத்தவும்.",
        ],
    },
    "Potato___Late_blight": {
        "diagnosis_ta": "தாமத இலைக் கருகல்",
        "description_en": "A fast-spreading oomycete disease causing dark water-soaked patches on leaves and tuber rot in cool, wet weather.",
        "description_ta": "குளிர் மற்றும் ஈரப்பதத்தில் வேகமாகப் பரவி இலைகளில் கருகலும் கிழங்கு அழுகலும் ஏற்படுத்தும் தீவிர நோய்.",
        "tips_en": [
            "Act quickly: late blight spreads rapidly in cool, wet conditions.",
            "Remove and destroy badly infected foliage away from the field (do not compost).",
            "Consult an agricultural officer immediately for targeted protective fungicide.",
        ],
        "tips_ta": [
            "உடனடி நடவடிக்கை எடுக்கவும்: குளிர் மற்றும் ஈரப்பதத்தில் இந்நோய் மிக வேகமாகப் பரவும்.",
            "பாதிக்கப்பட்ட இலைகளை அகற்றி வயலுக்கு வெளியே அழிக்கவும் (உரமாக்க வேண்டாம்).",
            "உரிய பூஞ்சைக் கொல்லி பரிந்துரைக்கு உடனடியாக வேளாண் அதிகாரியை அணுகவும்.",
        ],
    },
    "Squash___Powdery_mildew": {
        "diagnosis_ta": "தூள் பூஞ்சை நோய்",
        "description_en": "A common fungal disease forming white powdery patches across leaf surfaces, weakening the vine.",
        "description_ta": "இலைகளின் மேற்பரப்பில் வெள்ளை தூள் போன்ற பூஞ்சைப் படலத்தை உருவாக்கி கொடியைப் பலவீனப்படுத்தும் நோய்.",
        "tips_en": [
            "Ensure wide spacing and sunlight so leaves dry quickly.",
            "Water at the base rather than wetting leaves.",
            "Consider neem oil, potassium bicarbonate, or recommended fungicide sprays.",
        ],
        "tips_ta": [
            "இலைகள் விரைவில் உலர போதிய இடைவெளியும் சூரிய ஒளியும் கிடைக்கச் செய்யவும்.",
            "இலைகளை நனைக்காமல் மண்ணின் அடிப்பகுதியில் நீர் பாய்ச்சவும்.",
            "வேப்ப எண்ணெய் அல்லது பரிந்துரைக்கப்பட்ட பூஞ்சைக் கொல்லியைப் பயன்படுத்தவும்.",
        ],
    },
    "Strawberry___Leaf_scorch": {
        "diagnosis_ta": "இலைக் கருகல்",
        "description_en": "A fungal disease causing dark purple spots that merge and make leaf edges look dry and scorched.",
        "description_ta": "அடர் ஊதாப் புள்ளிகள் இணைந்து இலை விளிம்புகள் கருகியது போலத் தோன்றச் செய்யும் பூஞ்சை நோய்.",
        "tips_en": [
            "Remove and discard scorched old leaves to reduce fungal spores.",
            "Avoid overhead watering and use clean mulch to prevent soil splash.",
            "Improve bed drainage and space plants for airflow.",
        ],
        "tips_ta": [
            "பூஞ்சை வித்துக்களைக் குறைக்க கருகிய பழைய இலைகளை அகற்றவும்.",
            "மண் தெறிப்பதைத் தடுக்க மேலிருந்து நீர் ஊற்றுவதைத் தவிர்த்து மூடாக்கு இடவும்.",
            "வடிகால் வசதியை மேம்படுத்தி காற்றோட்டத்திற்கு இடைவெளி விடவும்.",
        ],
    },
    "Tomato___Bacterial_spot": {
        "diagnosis_ta": "பாக்டீரியா இலைப் புள்ளி",
        "description_en": "A bacterial infection producing small dark greasy spots on leaves and fruit, causing yellowing and defoliation.",
        "description_ta": "இலைகள் மற்றும் காய்களில் சிறிய கருப்புப் புள்ளிகளை உருவாக்கி மஞ்சளாதலும் இலை உதிர்தலும் ஏற்படுத்தும் பாக்டீரியா நோய்.",
        "tips_en": [
            "Remove spotted leaves early and avoid handling wet plants.",
            "Use drip or base watering instead of overhead sprinklers.",
            "Rotate out of tomato/pepper crops and consult a local expert for copper sprays.",
        ],
        "tips_ta": [
            "புள்ளிகள் உள்ள இலைகளை ஆரம்பத்திலேயே அகற்றி ஈரமான செடிகளைத் தொடுவதைத் தவிர்க்கவும்.",
            "தெளிப்பானுக்குப் பதிலாக சொட்டுநீர் அல்லது வேர்ப்பகுதி நீர்ப்பாசனம் செய்யவும்.",
            "பயிர் சுழற்சி செய்து செம்பு தெளிப்பு குறித்து வேளாண் நிபுணரிடம் ஆலோசிக்கவும்.",
        ],
    },
    "Tomato___Early_blight": {
        "diagnosis_ta": "ஆரம்ப இலைக் கருகல்",
        "description_en": "A fungal disease marked by target-like brown spots with concentric rings on lower leaves.",
        "description_ta": "கீழ் இலைகளில் வட்ட வளையங்கள் கொண்ட இலக்கு வடிவ பழுப்புப் புள்ளிகளை உருவாக்கும் பூஞ்சை நோய்.",
        "tips_en": [
            "Prune lower yellowing leaves with concentric ring spots.",
            "Apply mulch around the base to stop soil-borne spores from splashing up.",
            "Stake plants for airflow and consult an extension officer on preventive fungicides.",
        ],
        "tips_ta": [
            "வட்ட வளையப் புள்ளிகள் கொண்ட கீழ் இலைகளை வெட்டி அகற்றவும்.",
            "மண்ணில் உள்ள பூஞ்சை இலைகளில் தெறிக்காமல் தடுக்க மூடாக்கு இடவும்.",
            "காற்றோட்டத்திற்குக் குச்சி நட்டுக் கட்டி, பூஞ்சைக் கொல்லி ஆலோசனை பெறவும்.",
        ],
    },
    "Tomato___Late_blight": {
        "diagnosis_ta": "தாமத இலைக் கருகல்",
        "description_en": "A destructive, fast-spreading disease causing dark wet blotches on leaves, stems, and fruits.",
        "description_ta": "இலை, தண்டு மற்றும் காய்களில் கருப்பு ஈரப் படலங்களை உருவாக்கி மிக வேகமாகப் பரவும் தீவிர நோய்.",
        "tips_en": [
            "Act immediately: isolate and remove severely infected leaves or plants.",
            "Do not compost infected material; seal and dispose of it safely.",
            "Seek urgent local agricultural advice for protective fungicide treatment.",
        ],
        "tips_ta": [
            "உடனடியாகச் செயல்படவும்: கடுமையாகப் பாதிக்கப்பட்ட இலைகள் அல்லது செடிகளைத் தனிமைப்படுத்தி அகற்றவும்.",
            "பாதிக்கப்பட்ட செடிகளை உரக் குழியில் போடாமல் பாதுகாப்பாக அழிக்கவும்.",
            "பாதுகாப்பு பூஞ்சைக் கொல்லிக்கு உடனடியாக வேளாண் அதிகாரியை அணுகவும்.",
        ],
    },
    "Tomato___Leaf_Mold": {
        "diagnosis_ta": "இலைப் பூஞ்சை",
        "description_en": "A fungal disease thriving in high humidity, causing pale yellow patches on top and velvety olive mold underneath leaves.",
        "description_ta": "அதிக ஈரப்பதத்தில் வளரும் பூஞ்சை நோய்; இலை மேற்புறத்தில் மஞ்சள் புள்ளிகளும் அடிப்புறத்தில் பச்சைப் பூஞ்சையும் தோன்றும்.",
        "tips_en": [
            "Increase ventilation—especially in greenhouses or shaded beds.",
            "Water early at soil level to keep leaf surfaces dry overnight.",
            "Remove affected leaves and apply a recommended fungicide if spreading.",
        ],
        "tips_ta": [
            "குறிப்பாகப் பசுமைக் குடில்கள் மற்றும் நிழல் பாத்திகளில் காற்றோட்டத்தை அதிகரிக்கவும்.",
            "இரவில் இலைகள் உலர்ந்திருக்க காலை நேரத்தில் வேர்ப்பகுதியில் நீர் பாய்ச்சவும்.",
            "பாதிக்கப்பட்ட இலைகளை அகற்றி, பரவல் இருந்தால் பூஞ்சைக் கொல்லியைப் பயன்படுத்தவும்.",
        ],
    },
    "Tomato___Septoria_leaf_spot": {
        "diagnosis_ta": "செப்டோரியா இலைப் புள்ளி",
        "description_en": "A fungal disease producing numerous small circular spots with dark borders and grayish centers on lower leaves.",
        "description_ta": "கீழ் இலைகளில் கருப்பு விளிம்பும் சாம்பல் மையமும் கொண்ட பல சிறிய வட்டப் புள்ளிகளை உருவாக்கும் பூஞ்சை நோய்.",
        "tips_en": [
            "Remove lower spotted leaves promptly and clean up plant debris.",
            "Mulch the soil base and avoid overhead watering.",
            "Rotate crops annually and ask a specialist about protective fungicide sprays.",
        ],
        "tips_ta": [
            "கீழேயுள்ள புள்ளி இலைகளை உடனடியாக அகற்றிப் பயிர்க் கழிவுகளைச் சுத்தம் செய்யவும்.",
            "மண்ணில் மூடாக்கு இட்டு மேலிருந்து நீர்ப்பாசனம் செய்வதைத் தவிர்க்கவும்.",
            "ஆண்டுதோறும் பயிர் சுழற்சி செய்து பூஞ்சைக் கொல்லி குறித்து நிபுணரிடம் கேட்கவும்.",
        ],
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "diagnosis_ta": "சிலந்திப் பூச்சித் தாக்குதல்",
        "description_en": "A pest infestation causing tiny yellow speckles, bronzed leaves, and fine webbing on leaf undersides.",
        "description_ta": "இலைகளில் சிறிய மஞ்சள் புள்ளிகள் மற்றும் அடிப்பகுதியில் மெல்லிய சிலந்தி வலைகளை உருவாக்கும் பூச்சித் தாக்குதல்.",
        "tips_en": [
            "Check leaf undersides for fine webbing and tiny moving mites.",
            "Rinse dust off leaves with water and remove heavily infested leaves.",
            "Consider neem oil or insecticidal soap; avoid harsh broad-spectrum sprays that harm beneficial insects.",
        ],
        "tips_ta": [
            "இலைகளின் அடிப்பகுதியில் மெல்லிய வலைகள் மற்றும் சிறிய பூச்சிகள் உள்ளதா எனப் பார்க்கவும்.",
            "இலைகளில் உள்ள தூசியை நீரால் கழுவி, அதிகம் பாதிக்கப்பட்ட இலைகளை அகற்றவும்.",
            "வேப்ப எண்ணெய் அல்லது பூச்சிக்கொல்லி சோப்பைப் பயன்படுத்தவும்; நன்மை செய்யும் பூச்சிகளுக்குக் கேடான மருந்துகளைத் தவிர்க்கவும்.",
        ],
    },
    "Tomato___Target_spot": {
        "diagnosis_ta": "இலக்கு வடிவ இலைப் புள்ளி",
        "description_en": "A fungal disease creating dark brown circular lesions with subtle concentric rings on leaves and fruit.",
        "description_ta": "இலைகள் மற்றும் காய்களில் வட்ட வளையங்களுடன் அடர் பழுப்புப் புள்ளிகளை ஏற்படுத்தும் பூஞ்சை நோய்.",
        "tips_en": [
            "Remove heavily spotted lower leaves to reduce humidity and spores.",
            "Maintain good plant spacing and stake vines off the ground.",
            "Apply recommended fungicide early if warm, humid weather persists.",
        ],
        "tips_ta": [
            "ஈரப்பதத்தையும் வித்துக்களையும் குறைக்க அதிக புள்ளிகள் உள்ள கீழ் இலைகளை அகற்றவும்.",
            "நல்ல இடைவெளி விட்டுக் கொடிகளைக் குச்சிகளில் கட்டி வளர்க்கவும்.",
            "வெப்பமும் ஈரப்பதமும் தொடர்ந்தால் பரிந்துரைக்கப்பட்ட பூஞ்சைக் கொல்லியை முன்கூட்டியே தெளிக்கவும்.",
        ],
    },
    "Tomato___Tomato_Yellow_leaf_Curl_Virus": {
        "diagnosis_ta": "தக்காளி மஞ்சள் இலை சுருட்டு வைரஸ்",
        "description_en": "A viral disease transmitted by whiteflies, causing upward curling, yellowing leaves, and stunted plant growth.",
        "description_ta": "வெள்ளை ஈக்களால் பரவும் வைரஸ் நோய்; இலைகள் மஞ்சளாகி மேல்நோக்கிச் சுருண்டு செடி வளர்ச்சி குன்றும்.",
        "tips_en": [
            "Control whiteflies immediately—they transmit this virus between plants (no direct cure for infected plants).",
            "Remove and bag severely curled plants to protect healthy neighbors.",
            "Use sticky traps, insect netting, and virus-resistant tomato varieties.",
        ],
        "tips_ta": [
            "இவ்வைரஸைப் பரப்பும் வெள்ளை ஈக்களை உடனடியாகக் கட்டுப்படுத்தவும் (பாதிக்கப்பட்ட செடிக்கு நேரடி மருந்து இல்லை).",
            "மற்ற செடிகளைக் காக்க கடுமையாகச் சுருண்ட செடிகளை அகற்றி அப்புறப்படுத்தவும்.",
            "மஞ்சள் ஒட்டும் பொறிகள், பூச்சி வலை மற்றும் வைரஸ் எதிர்ப்பு ரகங்களைப் பயன்படுத்தவும்.",
        ],
    },
    "Tomato___Tomato_mosaic_Virus": {
        "diagnosis_ta": "தக்காளி மொசைக் வைரஸ்",
        "description_en": "A contagious viral disease causing mottled light-and-dark green mosaic patterns and distorted leaves.",
        "description_ta": "இலைகளில் வெளிர் மற்றும் அடர் பச்சை மொசைக் வடிவமும் இலைச் சிதைவும் ஏற்படுத்தும் தொற்று வைரஸ் நோய்.",
        "tips_en": [
            "Remove infected plants carefully to avoid brushing healthy foliage.",
            "Wash hands and disinfect tools with soap or diluted bleach after handling plants.",
            "Use certified virus-free seeds and resistant varieties for the next crop.",
        ],
        "tips_ta": [
            "ஆரோக்கியமான செடிகளில் உராயாமல் நோயுற்ற செடிகளைக் கவனமாக அகற்றவும்.",
            "செடிகளைத் தொட்ட பிறகு கைகளைக் கழுவி கருவிகளைக் கிருமிநாசினியால் சுத்தம் செய்யவும்.",
            "அடுத்த சாகுபடிக்கு சான்றளிக்கப்பட்ட வைரஸற்ற விதைகள் மற்றும் எதிர்ப்பு ரகங்களைப் பயன்படுத்தவும்.",
        ],
    },
}


def format_term(raw_value: str) -> str:
    return raw_value.replace("_", " ").replace("( ", "(").replace(" )", ")").strip()


def get_analysis_details(label: str) -> dict:
    raw_plant, raw_diagnosis = label.split("___", 1)
    display_plant = format_term(raw_plant)
    display_diagnosis = format_term(raw_diagnosis)
    is_healthy = raw_diagnosis.lower() == "healthy"

    if is_healthy:
        return {
            "plant": display_plant,
            "plant_ta": PLANT_NAMES_TA.get(display_plant, display_plant),
            "diagnosis": "Healthy",
            "diagnosis_ta": "ஆரோக்கியமானது",
            "status": "Healthy",
            "status_ta": "ஆரோக்கியமானது",
            "is_healthy": True,
            "description_en": HEALTHY_DESCRIPTION_EN,
            "description_ta": HEALTHY_DESCRIPTION_TA,
            "tips_en": HEALTHY_TIPS_EN,
            "tips_ta": HEALTHY_TIPS_TA,
        }

    info = DISEASE_INFO.get(label, {})
    return {
        "plant": display_plant,
        "plant_ta": PLANT_NAMES_TA.get(display_plant, display_plant),
        "diagnosis": display_diagnosis,
        "diagnosis_ta": info.get("diagnosis_ta", display_diagnosis),
        "status": "Diseased",
        "status_ta": "நோய் பாதிப்பு",
        "is_healthy": False,
        "description_en": info.get(
            "description_en",
            "Visible signs of a possible plant leaf disease were detected.",
        ),
        "description_ta": info.get(
            "description_ta",
            "இலையில் சாத்தியமான நோய்க்கான அறிகுறிகள் கண்டறியப்பட்டுள்ளன.",
        ),
        "tips_en": info.get(
            "tips_en",
            [
                "Isolate affected leaves and avoid overhead watering.",
                "Monitor nearby plants for similar symptoms.",
                "Consult a local agricultural specialist with this report for exact treatment.",
            ],
        ),
        "tips_ta": info.get(
            "tips_ta",
            [
                "பாதிக்கப்பட்ட இலைகளைத் தனிமைப்படுத்தி மேலிருந்து நீர்ப்பாசனம் செய்வதைத் தவிர்க்கவும்.",
                "அருகிலுள்ள செடிகளில் இதே அறிகுறிகள் உள்ளதா எனக் கண்காணிக்கவும்.",
                "சரியான சிகிச்சைக்கு இந்த அறிக்கையுடன் வேளாண் நிபுணரை அணுகவும்.",
            ],
        ),
    }
