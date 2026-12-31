/* ==================================
   LEAF DOCTOR - MAIN JAVASCRIPT
   Live Camera Leaf Monitoring +
   Region Localization + Disease AI +
   Gmail Alerts (English & Tamil)
================================== */

const GOOGLE_CLIENT_ID =
    "389961395380-60j8dq2j6ci4bscuql6ujcqiqsnkfrpt.apps.googleusercontent.com";

const BACKEND_URL =
    !window.location.protocol.startsWith("http")
        ? "http://127.0.0.1:5000"
        : ["5500", "5501"].includes(window.location.port)
            ? `${window.location.protocol}//${window.location.hostname}:5000`
            : window.location.origin;

const MONITOR_INTERVAL_MS = 1400;
const FRAME_DIFF_THRESHOLD = 4.5; // Average grayscale delta (0..255) to skip unchanged frames

let googleSessionToken = null;
let signedInEmail = null;

let currentLanguage = "en";
let latestReport = null;
let latestEmailState = null;
let latestDetections = [];
let cameraStream = null;
let cameraRequestId = 0;
let capturedLeafBlob = null;
let capturedImageURL = null;
let isAnalyzing = false;

// Live monitoring state
let isMonitoring = false;
let monitorTimer = null;
let monitorInFlight = false;
let lastFrameSignature = null;

/* ==================================
   TRANSLATIONS
================================== */

const translations = {
    en: {
        pageTitle: "Leaf Doctor | Plant Health",
        languageLabel: "Choose language",
        loginStepBadge: "STEP 1 · VERIFIED ACCESS",
        loginTitle: "Welcome to Leaf Doctor",
        loginSubtitle: "Your AI-powered plant health assistant. Sign in with Google to monitor leaves and receive Gmail alerts.",
        loginPrompt: "Please sign in with your Google account.",
        loginNote: "SECURE GOOGLE SIGN-IN · LEAF DOCTOR",
        signedInAs: "VERIFIED EMAIL",
        reportDestinationLabel: "Disease alerts will be sent to:",

        mainMenu: "MAIN MENU",
        navOverview: "Overview",
        navAssessment: "Leaf assessment",
        navServices: "Services",
        navAbout: "About",
        navReports: "Reports",
        navSettings: "Settings",
        navInformation: "Information",
        scanNow: "SCAN NOW",
        viewAbout: "VIEW",
        viewReports: "VIEW REPORTS",
        chooseScanMethod: "Choose a scan method",
        chooseScanDescription: "Use your camera or select an existing leaf photograph.",
        growthAnalysis: "Growth Analysis",
        plantDetails: "Plant Details",
        plantsMonitored: "Plants Monitored",
        cameraScan: "CAMERA SCAN",
        cameraScanDescription: "Open the live camera and capture a clear leaf.",
        uploadOption: "UPLOAD IMAGE",
        uploadOptionDescription: "Choose a leaf photo from your device.",
        viewFullReport: "View Full Report",
        downloadPdf: "Download PDF Report",
        sendGmail: "Send Report via Gmail",
        scannedLeafHeading: "Your Scanned Leaf",
        reportId: "Report ID",
        scanDateTime: "Scan Date & Time",
        healthStatus: "Plant Health Status",
        encouragementTitle: "Keep Your Plant Healthy!",
        encouragementText: "Your plant needs proper care and regular monitoring. Follow the recommended care steps to help reduce the impact of the disease and support healthy plant growth.",
        healthyTitle: "Healthy Leaf Detected!",
        healthyText: "Your leaf appears healthy based on the AI assessment. Continue proper watering, sunlight management, and regular plant monitoring.",
        sidebarVersion: "LEAF DOCTOR · VERSION 1.0",
        headerSubtitle: "PLANT HEALTH SERVICES",
        headerTitle: "Plant health dashboard",
        heroEyebrow: "FIELD ASSESSMENT",
        heroTitleFirst: "PLANT HEALTH",
        heroTitleSecond: "made clearer.",
        heroDescription: "Continuously monitor live camera frames, detect plant leaf regions even when humans or objects appear, classify diseases, and send Gmail alerts only for confirmed diseases.",
        startAssessment: "Start an assessment",
        viewServices: "View services",
        plantImageAlt: "Healthy green plant",
        scannerEyebrow: "LIVE LEAF MONITORING",
        scannerTitle: "Scan Your Leaf",
        scannerDescription: "Start live monitoring to detect leaf regions in real time, or capture/upload a photo.",

        stepLogin: "Login",
        stepCapture: "Live Frame",
        stepCompress: "Compress",
        stepLeafCheck: "Leaf Region",
        stepDisease: "Disease AI",
        stepReport: "Alert & Tips",

        monitorIdle: "Monitoring stopped",
        monitorLive: "Live monitoring active...",
        monitorLeafHealthy: "Live: Healthy leaf detected",
        monitorLeafDiseased: "Live: Diseased leaf detected",
        monitorLeafUnknown: "Live: Leaf detected (disease uncertain)",
        monitorNoLeaf: "Live: No plant leaf detected",
        monitorError: "Live: Backend error — retrying...",

        startMonitoring: "Start Monitoring",
        stopMonitoring: "Stop Monitoring",
        captureLeaf: "Capture Leaf",
        uploadLeaf: "Upload Image",
        closeCamera: "Close Camera",
        scanAnother: "Scan Another Leaf",
        assessmentReport: "Leaf Detector Result",
        capturedLeafAlt: "Captured leaf frame",
        analyzingImage: "Analyzing frame...",

        resultHeader: "----- LEAF DETECTOR RESULT -----",
        labelPrediction: "Prediction",
        labelConfidence: "Confidence",
        labelPlant: "Plant",
        labelDisease: "Disease",
        labelStatus: "Status",
        labelResult: "Result",

        noLeafDetected: "No plant leaf detected.",
        diseaseNone: "None",
        unableToIdentify: "Unable to identify disease",

        badgeHealthy: "Healthy",
        badgeDisease: "Diseased",
        badgeUnknown: "Uncertain",
        badgeRejected: "Not a leaf",

        descriptionTitle: "Description",
        careTipsTitle: "Treatment Recommendation",
        aiDisclaimer: "AI-assisted screening only. Confirm with an agricultural specialist before chemical treatment.",

        servicesEyebrow: "OUR SERVICES",
        servicesTitle: "Practical plant health tools",
        serviceCaptureTitle: "Leaf region detection",
        serviceCaptureDescription: "Locates plant leaf regions in live camera frames even when humans or other objects are visible.",
        serviceScreenTitle: "Disease screening",
        serviceScreenDescription: "Classifies 38 plant leaf conditions using our MobileNetV2 deep learning model.",
        serviceEmailTitle: "Gmail alert reports",
        serviceEmailDescription: "Sends automatic Gmail alerts with cropped leaf images only for confirmed diseased leaves.",
        serviceCareTitle: "Tamil & English care tips",
        serviceCareDescription: "View clear disease descriptions and treatment steps in Tamil and English.",
        futureTag: "FUTURE ENHANCEMENT",
        futureTitle: "Live Monitoring System",
        futureDescription: "Continuous crop health monitoring with temperature, humidity, and soil moisture sensors plus immediate alerts.",
        aboutEyebrow: "ABOUT THE SERVICE",
        aboutTitle: "Built to support informed care.",
        aboutDescription: "Leaf Doctor provides an image-based screening to help growers assess plant leaves. Results are informational and should be confirmed with an agricultural specialist.",
        footerDescription: "Plant health screening and email reports",
        footerCopyright: "© 2026 Leaf Doctor",

        cameraStarting: "Starting camera...",
        cameraReady: "Camera ready! Click Start Monitoring, Capture Leaf, or Upload Image.",
        cameraUnsupported: "Camera not supported here. You can still use Upload Image.",
        cameraSecureContext: "Camera access requires HTTPS or localhost. Open this site securely or use Upload Image.",
        cameraDenied: "Camera permission denied. Allow camera access or use Upload Image.",
        cameraNotFound: "No camera found. You can still use Upload Image.",
        cameraBusy: "Camera is being used by another application. You can use Upload Image.",
        cameraConstraint: "No camera matches requested settings. You can use Upload Image.",
        cameraUnknown: "Unable to open camera ({name}). You can still use Upload Image.",
        needCamera: "Open the camera or use Upload Image.",
        unsupportedFileType: "Please upload a JPEG, PNG, or WebP image.",
        capturing: "Compressing frame...",
        imageSize: "Frame size: {size} KB",
        uploading: "Detecting leaf regions and analyzing...",
        screeningUnavailable: "Leaf screening is not available yet.",
        analysisComplete: "Analysis complete.",
        analysisRejected: "No plant leaf detected.",
        analysisUncertain: "No plant leaf detected clearly.",
        sessionExpired: "Your session expired. Please sign in with Google again.",
        lowConfidenceNote: "Note: Moderate confidence. Hold the leaf closer in clear light for higher accuracy.",
        emailSent: "Email sent successfully.",
        emailDuplicate: "Alert skipped (cooldown active for this disease).",
        emailFailed: "Email sending failed.",
        emailFailedConfig: "Email sending failed: configure SMTP_EMAIL and SMTP_APP_PASSWORD in backend/.env.",
        emailFailedAuth: "Email sending failed: verify SMTP_EMAIL and 16-character App Password in backend/.env.",
        backendFailed: "Server could not be reached. If hosted on Render, wait a moment and try again; if running locally, start Flask on port 5000.",
        serverStarting: "Server is waking up or temporarily busy (HTTP {status}). Please wait 30 seconds and try again.",
        imageCaptureFailed: "Image processing failed: {detail}",
        cameraClosed: "Camera closed.",
        loginRequired: "Please sign in with Google before scanning.",
        loginSuccess: "Google sign-in successful.",
        loginFailed: "Google sign-in failed. Please try again.",
        signingIn: "Verifying your Google account...",
        logout: "Sign out"
    },

    ta: {
        pageTitle: "லீஃப் டாக்டர் | தாவர ஆரோக்கியம்",
        languageLabel: "மொழியைத் தேர்ந்தெடுக்கவும்",
        loginStepBadge: "படி 1 · பாதுகாப்பான அணுகல்",
        loginTitle: "லீஃப் டாக்டருக்கு வரவேற்கிறோம்",
        loginSubtitle: "உங்கள் AI தாவர ஆரோக்கிய உதவியாளர். இலைகளைக் கண்காணிக்கவும் Gmail எச்சரிக்கைகளைப் பெறவும் Google மூலம் உள்நுழையவும்.",
        loginPrompt: "தயவுசெய்து உங்கள் Google கணக்கில் உள்நுழையவும்.",
        loginNote: "பாதுகாப்பான Google உள்நுழைவு · லீஃப் டாக்டர்",
        signedInAs: "சரிபார்க்கப்பட்ட மின்னஞ்சல்",
        reportDestinationLabel: "நோய் எச்சரிக்கை அனுப்பப்படும் மின்னஞ்சல்:",

        mainMenu: "முதன்மை பட்டியல்",
        navOverview: "கண்ணோட்டம்",
        navAssessment: "இலை பரிசோதனை",
        navServices: "சேவைகள்",
        navAbout: "சேவை பற்றி",
        navReports: "அறிக்கைகள்",
        navSettings: "அமைப்புகள்",
        navInformation: "தகவல்",
        scanNow: "இப்போது ஸ்கேன் செய்யுங்கள்",
        viewAbout: "பார்க்க",
        viewReports: "அறிக்கைகளைப் பார்க்க",
        chooseScanMethod: "ஸ்கேன் முறையைத் தேர்வு செய்யுங்கள்",
        chooseScanDescription: "கேமராவைப் பயன்படுத்தவும் அல்லது ஏற்கனவே உள்ள இலைப் படத்தைத் தேர்ந்தெடுக்கவும்.",
        growthAnalysis: "வளர்ச்சி பகுப்பாய்வு",
        plantDetails: "செடி விவரங்கள்",
        plantsMonitored: "கண்காணிக்கப்பட்ட செடிகள்",
        cameraScan: "கேமரா ஸ்கேன்",
        cameraScanDescription: "நேரடி கேமராவைத் திறந்து தெளிவான இலையைப் படம் எடுக்கவும்.",
        uploadOption: "படத்தைப் பதிவேற்று",
        uploadOptionDescription: "உங்கள் சாதனத்தில் இருந்து இலைப் படத்தைத் தேர்ந்தெடுக்கவும்.",
        viewFullReport: "முழு அறிக்கையைப் பார்",
        downloadPdf: "PDF அறிக்கையைப் பதிவிறக்கு",
        sendGmail: "Gmail மூலம் அறிக்கையை அனுப்பு",
        scannedLeafHeading: "உங்கள் ஸ்கேன் செய்யப்பட்ட இலை",
        reportId: "அறிக்கை அடையாளம்",
        scanDateTime: "ஸ்கேன் தேதி & நேரம்",
        healthStatus: "தாவர ஆரோக்கிய நிலை",
        encouragementTitle: "உங்கள் செடியை ஆரோக்கியமாக வைத்திருங்கள்!",
        encouragementText: "உங்கள் செடிக்கு சரியான பராமரிப்பும் தொடர்ச்சியான கண்காணிப்பும் அவசியம். பரிந்துரைக்கப்பட்ட பராமரிப்பு முறைகளைப் பின்பற்றி நோயின் பாதிப்பைக் குறைத்து, செடி ஆரோக்கியமாக வளர உதவுங்கள்.",
        healthyTitle: "ஆரோக்கியமான இலை கண்டறியப்பட்டுள்ளது!",
        healthyText: "AI பரிசோதனையின் அடிப்படையில் உங்கள் இலை ஆரோக்கியமாகத் தெரிகிறது. தொடர்ந்து சரியான நீர், சூரிய ஒளி மற்றும் பராமரிப்பை வழங்குங்கள்.",
        sidebarVersion: "லீஃப் டாக்டர் · பதிப்பு 1.0",
        headerSubtitle: "தாவர ஆரோக்கிய சேவைகள்",
        headerTitle: "தாவர ஆரோக்கியக் கண்ணோட்டம்",
        heroEyebrow: "வயல்வெளி மதிப்பீடு",
        heroTitleFirst: "தாவர ஆரோக்கியம்",
        heroTitleSecond: "தெளிவான பராமரிப்பு.",
        heroDescription: "நேரடி கேமராவைத் தொடர்ந்து கண்காணித்து, மனிதர்கள் அல்லது பொருட்கள் இருந்தாலும் தாவர இலைப் பகுதியை மட்டும் கண்டறிந்து நோய் பகுப்பாய்வு செய்கிறது.",
        startAssessment: "பரிசோதனையைத் தொடங்கு",
        viewServices: "சேவைகளைப் பார்க்க",
        plantImageAlt: "பசுமையான ஆரோக்கியமான செடி",
        scannerEyebrow: "நேரடி இலைக் கண்காணிப்பு",
        scannerTitle: "உங்கள் இலையைப் பரிசோதிக்கவும்",
        scannerDescription: "நேரடி கண்காணிப்பைத் தொடங்கவும் அல்லது படம் எடுக்க / பதிவேற்றவும்.",

        stepLogin: "உள்நுழைவு",
        stepCapture: "நேரடிப் படம்",
        stepCompress: "சுருக்கம்",
        stepLeafCheck: "இலைப் பகுதி",
        stepDisease: "நோய் AI",
        stepReport: "எச்சரிக்கை & குறிப்பு",

        monitorIdle: "கண்காணிப்பு நிறுத்தப்பட்டுள்ளது",
        monitorLive: "நேரடி கண்காணிப்பு நடைபெறுகிறது...",
        monitorLeafHealthy: "நேரடி: ஆரோக்கியமான இலை கண்டறியப்பட்டது",
        monitorLeafDiseased: "நேரடி: நோய் பாதித்த இலை கண்டறியப்பட்டது",
        monitorLeafUnknown: "நேரடி: இலை கண்டறியப்பட்டது (நோய் தெளிவில்லை)",
        monitorNoLeaf: "நேரடி: தாவர இலை எதுவும் கண்டறியப்படவில்லை",
        monitorError: "நேரடி: சேவையகப் பிழை — மீண்டும் முயற்சிக்கிறது...",

        startMonitoring: "கண்காணிப்பைத் தொடங்கு",
        stopMonitoring: "கண்காணிப்பை நிறுத்து",
        captureLeaf: "இலையைப் படம் எடு",
        uploadLeaf: "படத்தைப் பதிவேற்று",
        closeCamera: "கேமராவை மூடு",
        scanAnother: "மற்றொரு இலையை ஸ்கேன் செய்",
        assessmentReport: "இலை பரிசோதனை முடிவு",
        capturedLeafAlt: "படம் எடுக்கப்பட்ட இலை",
        analyzingImage: "படம் பகுப்பாய்வு செய்யப்படுகிறது...",

        resultHeader: "----- இலை பரிசோதனை முடிவு -----",
        labelPrediction: "கணிப்பு",
        labelConfidence: "நம்பகத்தன்மை",
        labelPlant: "தாவரம்",
        labelDisease: "நோய்",
        labelStatus: "நிலை",
        labelResult: "முடிவு",

        noLeafDetected: "தாவர இலை எதுவும் கண்டறியப்படவில்லை.",
        diseaseNone: "இல்லை",
        unableToIdentify: "நோயை அடையாளம் காண முடியவில்லை",

        badgeHealthy: "ஆரோக்கியமானது",
        badgeDisease: "நோய் பாதிப்பு",
        badgeUnknown: "தெளிவில்லை",
        badgeRejected: "இலை அல்ல",

        descriptionTitle: "விளக்கம்",
        careTipsTitle: "சிகிச்சைப் பரிந்துரை",
        aiDisclaimer: "இது AI உதவி மதிப்பீடு மட்டுமே. ரசாயன மருந்து தெளிப்பதற்கு முன் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்.",

        servicesEyebrow: "எங்கள் சேவைகள்",
        servicesTitle: "தாவர பராமரிப்புக்கான கருவிகள்",
        serviceCaptureTitle: "இலைப் பகுதி கண்டறிதல்",
        serviceCaptureDescription: "மனிதர்கள் அல்லது பிற பொருட்கள் இருந்தாலும் தாவர இலைப் பகுதியைத் தனியாகக் கண்டறிகிறது.",
        serviceScreenTitle: "நோய் பரிசோதனை",
        serviceScreenDescription: "MobileNetV2 மாடல் மூலம் 38 தாவர இலை நிலைகளைக் கண்டறிகிறது.",
        serviceEmailTitle: "Gmail அறிக்கை எச்சரிக்கைகள்",
        serviceEmailDescription: "உறுதிப்படுத்தப்பட்ட இலை நோய்களுக்கு மட்டுமே இலைப் படத்துடன் Gmail எச்சரிக்கை அனுப்புகிறது.",
        serviceCareTitle: "தமிழ் & ஆங்கில குறிப்புகள்",
        serviceCareDescription: "நோய் விளக்கத்தையும் சிகிச்சை வழிகளையும் தமிழ் மற்றும் ஆங்கிலத்தில் காணலாம்.",
        futureTag: "எதிர்கால மேம்பாடு",
        futureTitle: "நேரடி கண்காணிப்பு அமைப்பு",
        futureDescription: "வெப்பநிலை, ஈரப்பதம், மண் ஈரப்பத சென்சார்களுடன் தொடர் கண்காணிப்பு மற்றும் உடனடி எச்சரிக்கைகள்.",
        aboutEyebrow: "சேவை பற்றி",
        aboutTitle: "சரியான பராமரிப்புக்கு உதவும் சேவை.",
        aboutDescription: "இலைகளின் நிலையை மதிப்பிட லீஃப் டாக்டர் உதவுகிறது. முடிவுகளை வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்.",
        footerDescription: "தாவர ஆரோக்கியப் பரிசோதனை மற்றும் மின்னஞ்சல் அறிக்கைகள்",
        footerCopyright: "© 2026 லீஃப் டாக்டர்",

        cameraStarting: "கேமரா தொடங்குகிறது...",
        cameraReady: "கேமரா தயார்! கண்காணிப்பைத் தொடங்கு, படம் எடு, அல்லது பதிவேற்று.",
        cameraUnsupported: "கேமரா ஆதரிக்கப்படவில்லை. படத்தைப் பதிவேற்று பொத்தானைப் பயன்படுத்தலாம்.",
        cameraSecureContext: "கேமராவைப் பயன்படுத்த HTTPS அல்லது localhost தேவை. பாதுகாப்பான இணையதளத்தைத் திறக்கவும் அல்லது படத்தைப் பதிவேற்றவும்.",
        cameraDenied: "கேமரா அனுமதி மறுக்கப்பட்டது. படத்தைப் பதிவேற்று பொத்தானைப் பயன்படுத்தலாம்.",
        cameraNotFound: "கேமரா கிடைக்கவில்லை. படத்தைப் பதிவேற்று பொத்தானைப் பயன்படுத்தலாம்.",
        cameraBusy: "மற்றொரு செயலி கேமராவைப் பயன்படுத்துகிறது. படத்தைப் பதிவேற்றலாம்.",
        cameraConstraint: "கேமரா அமைப்பு பொருந்தவில்லை. படத்தைப் பதிவேற்றலாம்.",
        cameraUnknown: "கேமராவைத் திறக்க முடியவில்லை ({name}). படத்தைப் பதிவேற்றலாம்.",
        needCamera: "கேமராவைத் திறக்கவும் அல்லது படத்தைப் பதிவேற்றவும்.",
        unsupportedFileType: "JPEG, PNG, அல்லது WebP படத்தைப் பதிவேற்றவும்.",
        capturing: "படம் சுருக்கப்படுகிறது...",
        imageSize: "பட அளவு: {size} KB",
        uploading: "இலைப் பகுதி கண்டறிந்து பகுப்பாய்வு செய்கிறது...",
        screeningUnavailable: "இலைப் பரிசோதனை தற்போது கிடைக்கவில்லை.",
        analysisComplete: "பகுப்பாய்வு முடிந்தது.",
        analysisRejected: "தாவர இலை எதுவும் கண்டறியப்படவில்லை.",
        analysisUncertain: "தாவர இலை தெளிவாகக் கண்டறியப்படவில்லை.",
        sessionExpired: "உங்கள் அமர்வு முடிந்தது. மீண்டும் Google மூலம் உள்நுழையவும்.",
        lowConfidenceNote: "குறிப்பு: மிதமான நம்பகத்தன்மை. துல்லியமான முடிவிற்கு இலையை நல்ல வெளிச்சத்தில் அருகில் காட்டவும்.",
        emailSent: "மின்னஞ்சல் வெற்றிகரமாக அனுப்பப்பட்டது.",
        emailDuplicate: "எச்சரிக்கை தவிர்க்கப்பட்டது (சமீபத்தில் அனுப்பப்பட்டது).",
        emailFailed: "மின்னஞ்சல் அனுப்புதல் தோல்வியடைந்தது.",
        emailFailedConfig: "மின்னஞ்சல் அனுப்புதல் தோல்வியடைந்தது: backend/.env-ல் SMTP_EMAIL மற்றும் SMTP_APP_PASSWORD அமைக்கவும்.",
        emailFailedAuth: "மின்னஞ்சல் அனுப்புதல் தோல்வியடைந்தது: backend/.env-ல் SMTP_EMAIL மற்றும் 16 எழுத்து App Password-ஐச் சரிபார்க்கவும்.",
        backendFailed: "சேவையகத்தைத் தொடர்புகொள்ள முடியவில்லை. Render-ல் இருந்தால் சிறிது நேரம் கழித்து மீண்டும் முயற்சிக்கவும்; local-ல் Flask port 5000-ல் இயங்குகிறதா எனச் சரிபார்க்கவும்.",
        serverStarting: "சேவையகம் தொடங்குகிறது அல்லது பிசியாக உள்ளது (HTTP {status}). 30 விநாடிகள் கழித்து மீண்டும் முயற்சிக்கவும்.",
        imageCaptureFailed: "படச் செயலாக்கம் தோல்வியடைந்தது: {detail}",
        cameraClosed: "கேமரா மூடப்பட்டது.",
        loginRequired: "ஸ்கேன் செய்வதற்கு முன் Google மூலம் உள்நுழையவும்.",
        loginSuccess: "Google உள்நுழைவு வெற்றிகரமாக முடிந்தது.",
        loginFailed: "Google உள்நுழைவு தோல்வியடைந்தது. மீண்டும் முயற்சிக்கவும்.",
        signingIn: "Google கணக்கு சரிபார்க்கப்படுகிறது...",
        logout: "வெளியேறு"
    }
};

/* ==================================
   TRANSLATION FUNCTIONS
================================== */

function translate(key, values = {}) {
    const words = translations[currentLanguage] || translations.en;
    let message = words[key] || translations.en[key] || key;

    Object.entries(values).forEach(([name, value]) => {
        message = message.replaceAll(`{${name}}`, String(value));
    });

    return message;
}

function setTranslatedText(element, key, values = {}) {
    if (!element) return;

    element.dataset.translationKey = key;
    element.dataset.translationValues = JSON.stringify(values);
    element.textContent = translate(key, values);
}

function clearTranslatedText(element) {
    if (!element) return;

    element.textContent = "";
    delete element.dataset.translationKey;
    delete element.dataset.translationValues;
}

function changeLanguage(language) {
    currentLanguage = translations[language] ? language : "en";

    document.documentElement.lang = currentLanguage;
    document.body.classList.toggle("tamil", currentLanguage === "ta");
    document.title = translate("pageTitle");

    const mainSelect = document.getElementById("languageSelect");
    const loginSelect = document.getElementById("loginLanguageSelect");
    if (mainSelect) mainSelect.value = currentLanguage;
    if (loginSelect) loginSelect.value = currentLanguage;

    document.querySelectorAll("[data-i18n]").forEach(element => {
        element.textContent = translate(element.dataset.i18n);
    });

    document.querySelectorAll("[data-i18n-aria]").forEach(element => {
        element.setAttribute("aria-label", translate(element.dataset.i18nAria));
    });

    document.querySelectorAll("[data-i18n-alt]").forEach(element => {
        element.alt = translate(element.dataset.i18nAlt);
    });

    document.querySelectorAll("[data-translation-key]").forEach(element => {
        const values = JSON.parse(element.dataset.translationValues || "{}");
        element.textContent = translate(element.dataset.translationKey, values);
    });

    if (latestReport) renderReport();
    if (latestDetections.length) drawDetectionBoxes(latestDetections);
}

["languageSelect", "loginLanguageSelect"].forEach(id => {
    const select = document.getElementById(id);
    if (select) {
        select.addEventListener("change", () => changeLanguage(select.value));
    }
});

changeLanguage("en");

/* ==================================
   WORKFLOW STEPPER, STATUS & LOADER
================================== */

const stepIds = [
    "stepLogin",
    "stepCapture",
    "stepCompress",
    "stepLeafCheck",
    "stepDisease",
    "stepReport"
];

function setStepState(stepId, state) {
    const el = document.getElementById(stepId);
    if (!el) return;
    el.classList.remove("is-active", "is-done", "is-error", "is-warn");
    if (state) el.classList.add(state);
}

function resetWorkflowSteps() {
    stepIds.forEach(id => setStepState(id, ""));
    setStepState("stepLogin", googleSessionToken ? "is-done" : "is-active");
}

function setMonitorStatus(key, mode = "") {
    const bar = document.getElementById("monitorStatusBar");
    const text = document.getElementById("monitorStatusText");
    if (bar) {
        bar.classList.remove("is-live", "is-alert");
        if (mode) bar.classList.add(mode);
    }
    if (text) setTranslatedText(text, key);
}

function setLoading(active, messageKey = "analyzingImage") {
    const loader = document.getElementById("analysisLoader");
    const loaderText = document.getElementById("loaderText");
    if (loader) loader.hidden = !active;
    if (active && loaderText) setTranslatedText(loaderText, messageKey);

    if (captureButton) captureButton.disabled = active;
    if (uploadButton) uploadButton.disabled = active;
}

/* ==================================
   GOOGLE SIGN-IN
================================== */

let googleButtonRendered = false;
let googleInitAttempts = 0;
let googleInitTimer = null;

function showGoogleButtonMessage(message) {
    const loginMessage = document.getElementById("loginMessage");
    if (loginMessage) {
        clearTranslatedText(loginMessage);
        loginMessage.textContent = message;
    }
}

function initializeGoogleSignIn() {
    const button = document.getElementById("googleSignInButton");
    if (!button || googleButtonRendered) return;

    if (!window.google || !window.google.accounts || !window.google.accounts.id) {
        googleInitAttempts += 1;

        if (googleInitAttempts <= 30) {
            if (googleInitTimer) clearTimeout(googleInitTimer);
            googleInitTimer = setTimeout(initializeGoogleSignIn, 500);
        } else {
            showGoogleButtonMessage(
                "Google Sign-In could not load. Check your internet connection and refresh the page."
            );
        }
        return;
    }

    try {
        window.google.accounts.id.initialize({
            client_id: GOOGLE_CLIENT_ID,
            callback: handleGoogleCredential,
            auto_select: false,
            cancel_on_tap_outside: true
        });

        const measuredWidth = Math.floor(button.getBoundingClientRect().width);
        const buttonWidth = measuredWidth > 0 ? Math.min(280, measuredWidth) : 280;

        button.innerHTML = "";
        window.google.accounts.id.renderButton(button, {
            type: "standard",
            theme: "outline",
            size: "large",
            shape: "rectangular",
            text: "signin_with",
            logo_alignment: "left",
            width: buttonWidth
        });

        googleButtonRendered = true;
        setTranslatedText(document.getElementById("loginMessage"), "loginPrompt");
    } catch (error) {
        console.error("Google button initialization error:", error);
        showGoogleButtonMessage(
            "Google Sign-In setup failed. Check the browser console and Google Client ID settings."
        );
    }
}

function googleIdentityLoadFailed() {
    showGoogleButtonMessage(
        "Google Sign-In could not load. Check your internet connection or browser extensions, then refresh."
    );
}

window.googleIdentityLoaded = initializeGoogleSignIn;
window.googleIdentityLoadFailed = googleIdentityLoadFailed;

document.addEventListener("DOMContentLoaded", initializeGoogleSignIn);

async function handleGoogleCredential(response) {
    const loginMessage = document.getElementById("loginMessage");

    try {
        setTranslatedText(loginMessage, "signingIn");

        const result = await fetch(`${BACKEND_URL}/api/auth/google`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ credential: response.credential })
        });

        const data = await result.json();

        if (!result.ok) {
            throw new Error(data.message || "Google verification failed.");
        }

        if (!data.session_token || !data.email) {
            throw new Error("Invalid login response from server.");
        }

        googleSessionToken = data.session_token;
        signedInEmail = data.email;

        document.getElementById("loginScreen").hidden = true;
        document.getElementById("home").hidden = false;

        const sidebarAccount = document.getElementById("sidebarAccount");
        const accountLabel = document.getElementById("signedInEmail");
        const scannerEmailValue = document.getElementById("scannerEmailValue");

        if (accountLabel) accountLabel.textContent = signedInEmail;
        if (scannerEmailValue) scannerEmailValue.textContent = signedInEmail;
        if (sidebarAccount) sidebarAccount.hidden = false;

        setStepState("stepLogin", "is-done");
        setTranslatedText(loginMessage, "loginSuccess");
    } catch (error) {
        console.error("Google login error:", error);
        setTranslatedText(loginMessage, "loginFailed");
    }
}

function signOutGoogle() {
    googleSessionToken = null;
    signedInEmail = null;
    latestReport = null;
    latestEmailState = null;

    if (window.google && window.google.accounts && window.google.accounts.id) {
        window.google.accounts.id.disableAutoSelect();
    }

    closeScanner();
    resetWorkflowSteps();

    const sidebarAccount = document.getElementById("sidebarAccount");
    const accountLabel = document.getElementById("signedInEmail");
    const scannerEmailValue = document.getElementById("scannerEmailValue");

    if (accountLabel) accountLabel.textContent = "";
    if (scannerEmailValue) scannerEmailValue.textContent = "";
    if (sidebarAccount) sidebarAccount.hidden = true;

    document.getElementById("home").hidden = true;
    document.getElementById("loginScreen").hidden = false;

    setTranslatedText(document.getElementById("loginMessage"), "loginRequired");
    window.scrollTo({ top: 0, behavior: "smooth" });
}

/* ==================================
   SIDEBAR NAVIGATION
================================== */

const sidebarLinks = document.querySelectorAll(".side-menu a");

sidebarLinks.forEach(link => {
    link.addEventListener("click", function () {
        sidebarLinks.forEach(item => item.classList.remove("active"));
        this.classList.add("active");
    });
});

const scannerNavLink = document.querySelector('.side-menu a[href="#scanner"]');
if (scannerNavLink) {
    scannerNavLink.addEventListener("click", function (event) {
        event.preventDefault();
        openScanner();
    });
}

/* ==================================
   UI ELEMENT REFERENCES
================================== */

const scannerSection = document.getElementById("scanner");
const cameraPreview = document.getElementById("cameraPreview");
const detectionOverlay = document.getElementById("detectionOverlay");
const captureCanvas = document.getElementById("captureCanvas");
const cameraMessage = document.getElementById("cameraMessage");
const startMonitorButton = document.getElementById("startMonitorButton");
const stopMonitorButton = document.getElementById("stopMonitorButton");
const captureButton = document.getElementById("captureButton");
const uploadButton = document.getElementById("uploadButton");
const leafFileInput = document.getElementById("leafFileInput");
const capturedResult = document.getElementById("capturedResult");
const leafImage = document.getElementById("leafImage");
const imageInfo = document.getElementById("imageInfo");
const statusBadge = document.getElementById("statusBadge");
const detectorResultText = document.getElementById("detectorResultText");
const descriptionBox = document.getElementById("descriptionBox");
const descriptionText = document.getElementById("descriptionText");
const emailStatus = document.getElementById("emailStatus");
const careTipsBox = document.getElementById("careTipsBox");
const careTipsList = document.getElementById("careTipsList");
const reportMetrics = document.getElementById("reportMetrics");
const reportEncouragement = document.getElementById("reportEncouragement");

if (leafFileInput) {
    leafFileInput.addEventListener("change", handleImageUpload);
}

/* ==================================
   LIVE BOUNDING BOX OVERLAY
================================== */

function clearOverlay() {
    latestDetections = [];
    if (!detectionOverlay) return;
    const ctx = detectionOverlay.getContext("2d");
    ctx.clearRect(0, 0, detectionOverlay.width, detectionOverlay.height);
}

function drawDetectionBoxes(detections) {
    latestDetections = detections || [];
    if (!detectionOverlay || !cameraPreview) return;

    const width = cameraPreview.clientWidth || 640;
    const height = cameraPreview.clientHeight || 360;
    if (detectionOverlay.width !== width || detectionOverlay.height !== height) {
        detectionOverlay.width = width;
        detectionOverlay.height = height;
    }

    const ctx = detectionOverlay.getContext("2d");
    ctx.clearRect(0, 0, width, height);

    // Map normalized video coordinates (0..1) through object-fit: cover rendering
    // so bounding boxes stay aligned on portrait mobile cameras and desktop webcams.
    const videoW = cameraPreview.videoWidth || width;
    const videoH = cameraPreview.videoHeight || height;
    const scale = Math.max(width / videoW, height / videoH);
    const renderedW = videoW * scale;
    const renderedH = videoH * scale;
    const offsetX = (width - renderedW) / 2;
    const offsetY = (height - renderedH) / 2;

    latestDetections.forEach(det => {
        const box = det.bbox;
        if (!box) return;

        const x = Math.max(0, offsetX + box.x * renderedW);
        const y = Math.max(0, offsetY + box.y * renderedH);
        const w = Math.min(width - x, box.w * renderedW);
        const h = Math.min(height - y, box.h * renderedH);
        if (w <= 0 || h <= 0) return;

        let color = "#1E6B45"; // Healthy green
        let label = currentLanguage === "ta"
            ? `${det.plant_ta || det.plant}: ${translate("badgeHealthy")}`
            : `${det.plant}: Healthy`;

        if (!det.disease_identified) {
            color = "#946200";
            label = translate("unableToIdentify");
        } else if (!det.is_healthy) {
            color = "#C04A1A";
            const diseaseText = currentLanguage === "ta" ? (det.prediction_ta || det.prediction) : det.prediction;
            label = `${diseaseText} (${Number(det.confidence).toFixed(0)}%)`;
        }

        ctx.strokeStyle = color;
        ctx.lineWidth = 3;
        ctx.strokeRect(x, y, w, h);

        ctx.font = "700 12px 'DM Sans', sans-serif";
        const textWidth = ctx.measureText(label).width;
        const tagH = 22;
        const tagY = Math.max(0, y - tagH);

        ctx.fillStyle = color;
        ctx.fillRect(x, tagY, Math.min(textWidth + 12, width - x), tagH);
        ctx.fillStyle = "#FFFFFF";
        ctx.fillText(label, x + 6, tagY + 15);
    });
}

/* ==================================
   FRAME SIGNATURE (SKIP STATIC FRAMES)
================================== */

const sigCanvas = document.createElement("canvas");
sigCanvas.width = 32;
sigCanvas.height = 24;

function computeFrameSignature(videoEl) {
    const ctx = sigCanvas.getContext("2d", { willReadFrequently: true });
    ctx.drawImage(videoEl, 0, 0, 32, 24);
    const data = ctx.getImageData(0, 0, 32, 24).data;
    const gray = new Uint8Array(32 * 24);
    for (let i = 0, j = 0; i < data.length; i += 4, j++) {
        gray[j] = (data[i] * 0.299 + data[i + 1] * 0.587 + data[i + 2] * 0.114) | 0;
    }
    return gray;
}

function frameDifference(sigA, sigB) {
    if (!sigA || !sigB || sigA.length !== sigB.length) return 255;
    let total = 0;
    for (let i = 0; i < sigA.length; i++) {
        total += Math.abs(sigA[i] - sigB[i]);
    }
    return total / sigA.length;
}

/* ==================================
   REPORT RENDERING
================================== */

function clearReportDisplay() {
    latestReport = null;
    latestEmailState = null;

    if (imageInfo) {
        imageInfo.hidden = true;
        clearTranslatedText(imageInfo);
    }
    if (statusBadge) {
        statusBadge.hidden = true;
        statusBadge.className = "status-badge";
        clearTranslatedText(statusBadge);
    }
    if (detectorResultText) {
        detectorResultText.textContent = "";
        detectorResultText.className = "detector-result-box";
    }
    if (descriptionBox) descriptionBox.hidden = true;
    if (descriptionText) descriptionText.textContent = "";
    if (emailStatus) {
        emailStatus.hidden = true;
        emailStatus.className = "email-status-box";
        clearTranslatedText(emailStatus);
    }
    if (careTipsBox) careTipsBox.hidden = true;
    if (careTipsList) careTipsList.innerHTML = "";
    if (reportMetrics) {
        reportMetrics.hidden = true;
        reportMetrics.innerHTML = "";
    }
}

function renderReport() {
    if (!latestReport) return;

    capturedResult.hidden = false;

    // Short, clean non-leaf result (no disease analysis, no email, no clutter)
    if (latestReport.type === "rejected" || latestReport.type === "uncertain") {
        imageInfo.hidden = true;
        descriptionBox.hidden = true;
        careTipsBox.hidden = true;
        emailStatus.hidden = true;
        if (reportMetrics) {
            reportMetrics.hidden = true;
            reportMetrics.innerHTML = "";
        }
        if (reportEncouragement) reportEncouragement.hidden = true;

        statusBadge.hidden = false;
        statusBadge.className = `status-badge ${latestReport.type === "rejected" ? "badge-error" : "badge-warn"}`;
        statusBadge.textContent = translate(latestReport.type === "rejected" ? "badgeRejected" : "badgeUnknown");

        detectorResultText.className = `detector-result-box ${latestReport.type === "rejected" ? "is-non-leaf" : "is-uncertain"}`;
        detectorResultText.textContent = [
            translate("resultHeader"),
            "",
            `${translate("labelPrediction")}: non_leaf`,
            `${translate("labelResult")}: ${translate("noLeafDetected")}`
        ].join("\n");
        return;
    }

    // Leaf result (Healthy / Diseased / Unable to identify disease)
    const plantDisplay = currentLanguage === "ta"
        ? (latestReport.plantTa || latestReport.plant)
        : latestReport.plant;
    const descriptionDisplay = currentLanguage === "ta"
        ? (latestReport.descriptionTa || latestReport.description)
        : latestReport.description;
    const tips = currentLanguage === "ta"
        ? (latestReport.careTipsTa || latestReport.careTips || [])
        : (latestReport.careTips || []);

    if (reportMetrics) {
        const statusText = latestReport.isHealthy
            ? translate("badgeHealthy")
            : (!latestReport.diseaseIdentified ? translate("badgeUnknown") : translate("badgeDisease"));
        const confidenceText = latestReport.diseaseIdentified
            ? `${Number(latestReport.confidence).toFixed(2)}%`
            : `${Number(latestReport.leafConfidence).toFixed(2)}%`;
        reportMetrics.hidden = false;
        reportMetrics.innerHTML = "";
        [
            [translate("reportId"), latestReport.reportId || "-"],
            [translate("labelPlant"), plantDisplay || "-"],
            [translate("healthStatus"), statusText],
            [translate("labelConfidence"), confidenceText],
            [translate("scanDateTime"), latestReport.detectedAt || "-"]
        ].forEach(([label, value]) => {
            const item = document.createElement("div");
            const span = document.createElement("span");
            span.textContent = label;
            const strong = document.createElement("strong");
            strong.textContent = value;
            item.append(span, strong);
            reportMetrics.appendChild(item);
        });
    }

    if (latestReport.sizeKB) {
        imageInfo.hidden = false;
        setTranslatedText(imageInfo, "imageSize", { size: latestReport.sizeKB });
    }

    const lines = [translate("resultHeader"), "", `${translate("labelPrediction")}: leaf`];

    statusBadge.hidden = false;
    if (!latestReport.diseaseIdentified) {
        statusBadge.className = "status-badge badge-warn";
        statusBadge.textContent = translate("badgeUnknown");
        lines.push(`${translate("labelConfidence")}: ${Number(latestReport.leafConfidence).toFixed(2)}%`);
        lines.push(`${translate("labelPlant")}: ${plantDisplay}`);
        lines.push(`${translate("labelDisease")}: ${translate("unableToIdentify")}`);
        lines.push(`${translate("labelStatus")}: ${translate("badgeUnknown")}`);
    } else if (latestReport.isHealthy) {
        statusBadge.className = "status-badge badge-healthy";
        statusBadge.textContent = translate("badgeHealthy");
        lines.push(`${translate("labelDisease")}: ${translate("diseaseNone")}`);
        lines.push(`${translate("labelStatus")}: ${translate("badgeHealthy")}`);
    } else {
        const diagnosisDisplay = currentLanguage === "ta"
            ? (latestReport.diagnosisTa || latestReport.diagnosis)
            : latestReport.diagnosis;
        statusBadge.className = "status-badge badge-disease";
        statusBadge.textContent = translate("badgeDisease");
        lines.push(`${translate("labelConfidence")}: ${Number(latestReport.confidence).toFixed(2)}%`);
        lines.push(`${translate("labelDisease")}: ${diagnosisDisplay}`);
        lines.push(`${translate("labelStatus")}: ${translate("badgeDisease")}`);
        if (latestReport.lowConfidence) {
            lines.push(translate("lowConfidenceNote"));
        }
    }

    detectorResultText.className = "detector-result-box";
    detectorResultText.textContent = lines.join("\n");

    if (descriptionDisplay) {
        descriptionBox.hidden = false;
        descriptionText.textContent = descriptionDisplay;
    } else {
        descriptionBox.hidden = true;
    }

    if (tips.length > 0) {
        careTipsBox.hidden = false;
        careTipsList.innerHTML = "";
        tips.forEach(tip => {
            const li = document.createElement("li");
            li.textContent = tip;
            careTipsList.appendChild(li);
        });
    } else {
        careTipsBox.hidden = true;
    }

    if (latestEmailState) {
        emailStatus.hidden = false;
        emailStatus.className = `email-status-box ${latestEmailState.variant}`;
        setTranslatedText(emailStatus, latestEmailState.key, latestEmailState.values || {});
    } else {
        emailStatus.hidden = true;
    }

    if (reportEncouragement) {
        const title = reportEncouragement.querySelector("strong");
        const text = reportEncouragement.querySelector("p");
        if (latestReport.isHealthy) {
            if (title) title.textContent = translate("healthyTitle");
            if (text) text.textContent = translate("healthyText");
        } else {
            if (title) title.textContent = translate("encouragementTitle");
            if (text) text.textContent = translate("encouragementText");
        }
        reportEncouragement.hidden = !latestReport.diseaseIdentified;
        if (latestReport.isHealthy) reportEncouragement.hidden = false;
    }
}

/* ==================================
   OPEN CAMERA
================================== */

async function ensureCameraOpen() {
    if (
        cameraStream &&
        cameraPreview.videoWidth &&
        cameraStream.getVideoTracks().some(track => track.readyState === "live")
    ) {
        return true;
    }

    if (cameraStream) {
        stopCameraStream();
    }

    if (window.isSecureContext === false) {
        setTranslatedText(cameraMessage, "cameraSecureContext");
        return false;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        setTranslatedText(cameraMessage, "cameraUnsupported");
        return false;
    }

    setTranslatedText(cameraMessage, "cameraStarting");
    const requestId = ++cameraRequestId;

    try {
        let stream;
        try {
            stream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: { ideal: "environment" } },
                audio: false
            });
        } catch (constraintError) {
            if (constraintError.name === "OverconstrainedError") {
                stream = await navigator.mediaDevices.getUserMedia({
                    video: true,
                    audio: false
                });
            } else {
                throw constraintError;
            }
        }

        if (requestId !== cameraRequestId || !scannerSection || scannerSection.hidden) {
            stream.getTracks().forEach(track => track.stop());
            return false;
        }

        cameraStream = stream;
        const videoTrack = stream.getVideoTracks()[0];
        if (videoTrack) {
            videoTrack.addEventListener("ended", () => {
                if (cameraStream === stream) {
                    stopMonitoring();
                    stopCameraStream();
                    setTranslatedText(cameraMessage, "cameraClosed");
                }
            });
        }

        cameraPreview.muted = true;
        cameraPreview.autoplay = true;
        cameraPreview.playsInline = true;
        cameraPreview.setAttribute("muted", "");
        cameraPreview.setAttribute("playsinline", "");
        cameraPreview.setAttribute("webkit-playsinline", "");
        cameraPreview.srcObject = stream;
        await cameraPreview.play();

        // Wait briefly for iOS Safari to populate videoWidth/videoHeight
        if (!cameraPreview.videoWidth || !cameraPreview.videoHeight) {
            await new Promise(resolve => {
                let settled = false;
                const done = () => {
                    if (settled) return;
                    settled = true;
                    cameraPreview.removeEventListener("loadedmetadata", done);
                    clearTimeout(timer);
                    resolve();
                };
                const timer = setTimeout(done, 1500);
                cameraPreview.addEventListener("loadedmetadata", done, { once: true });
            });
        }

        if (
            requestId !== cameraRequestId ||
            !stream.getVideoTracks().some(track => track.readyState === "live")
        ) {
            stream.getTracks().forEach(track => track.stop());
            if (cameraStream === stream) {
                cameraStream = null;
                cameraPreview.srcObject = null;
            }
            return false;
        }

        const cameraContainer = cameraPreview.closest(".camera-container");
        if (cameraContainer && cameraPreview.videoWidth && cameraPreview.videoHeight) {
            cameraContainer.style.aspectRatio = `${cameraPreview.videoWidth} / ${cameraPreview.videoHeight}`;
        }

        setTranslatedText(cameraMessage, "cameraReady");
        return true;
    } catch (error) {
        console.error("Camera error:", error);
        if (requestId !== cameraRequestId) {
            return false;
        }
        stopCameraStream();
        if (error.name === "NotAllowedError") {
            setTranslatedText(cameraMessage, "cameraDenied");
        } else if (error.name === "NotFoundError") {
            setTranslatedText(cameraMessage, "cameraNotFound");
        } else if (error.name === "NotReadableError") {
            setTranslatedText(cameraMessage, "cameraBusy");
        } else if (error.name === "OverconstrainedError") {
            setTranslatedText(cameraMessage, "cameraConstraint");
        } else {
            setTranslatedText(cameraMessage, "cameraUnknown", { name: error.name || "Unknown error" });
        }
        return false;
    }
}

async function openScanner() {
    if (!googleSessionToken) {
        setTranslatedText(document.getElementById("loginMessage"), "loginRequired");
        return;
    }
    const modal = document.getElementById("scanModal");
    if (modal) {
        modal.hidden = false;
        requestAnimationFrame(() => modal.classList.add("is-open"));
        document.body.classList.add("modal-open");
    }
}

function closeScanModal() {
    const modal = document.getElementById("scanModal");
    if (!modal) return;
    modal.classList.remove("is-open");
    document.body.classList.remove("modal-open");
    setTimeout(() => { modal.hidden = true; }, 180);
}

async function showScannerWorkspace() {
    closeScanModal();
    if (!scannerSection) return;
    scannerSection.hidden = false;
    scannerSection.scrollIntoView({ behavior: "smooth", block: "start" });
    resetWorkflowSteps();
    setStepState("stepCapture", "is-active");
    clearReportDisplay();
    clearOverlay();
    capturedResult.hidden = true;
    setLoading(false);
    setMonitorStatus("monitorIdle", "");
}

async function startCameraScan() {
    await showScannerWorkspace();
    await ensureCameraOpen();
}

function startUploadScan() {
    showScannerWorkspace().then(() => triggerImageUpload());
}

/* ==================================
   LIVE CONTINUOUS MONITORING CONTROLS
================================== */

async function startMonitoring() {
    if (isMonitoring) return;
    if (!googleSessionToken) {
        setTranslatedText(document.getElementById("loginMessage"), "loginRequired");
        return;
    }

    const ready = await ensureCameraOpen();
    if (!ready) return;

    isMonitoring = true;
    lastFrameSignature = null;
    if (startMonitorButton) startMonitorButton.disabled = true;
    if (stopMonitorButton) stopMonitorButton.disabled = false;

    setMonitorStatus("monitorLive", "is-live");
    setStepState("stepCapture", "is-active");

    runLiveMonitorTick();
    monitorTimer = setInterval(runLiveMonitorTick, MONITOR_INTERVAL_MS);
}

function stopMonitoring() {
    isMonitoring = false;
    if (monitorTimer) {
        clearInterval(monitorTimer);
        monitorTimer = null;
    }
    if (startMonitorButton) startMonitorButton.disabled = false;
    if (stopMonitorButton) stopMonitorButton.disabled = true;
    setMonitorStatus("monitorIdle", "");
}

async function runLiveMonitorTick() {
    if (!isMonitoring || monitorInFlight || isAnalyzing || document.hidden) return;
    if (!cameraStream || !cameraPreview.videoWidth) return;

    const sig = computeFrameSignature(cameraPreview);
    if (lastFrameSignature && frameDifference(sig, lastFrameSignature) < FRAME_DIFF_THRESHOLD) {
        return; // Frame unchanged — skip redundant backend request
    }
    lastFrameSignature = sig;

    monitorInFlight = true;
    try {
        captureCanvas.width = cameraPreview.videoWidth;
        captureCanvas.height = cameraPreview.videoHeight;
        captureCanvas.getContext("2d").drawImage(
            cameraPreview,
            0,
            0,
            captureCanvas.width,
            captureCanvas.height
        );

        const blob = await compressLeafImage(captureCanvas);
        const sizeKB = (blob.size / 1024).toFixed(2);
        capturedLeafBlob = blob;

        if (capturedImageURL) URL.revokeObjectURL(capturedImageURL);
        capturedImageURL = URL.createObjectURL(blob);
        leafImage.src = capturedImageURL;

        await sendFrameToBackend(blob, "live-frame.jpg", sizeKB, "/api/monitor/frame", true);
    } catch (error) {
        console.error("Live monitor error:", error);
        setMonitorStatus("monitorError", "is-alert");
    } finally {
        monitorInFlight = false;
    }
}

function scanAnotherLeaf() {
    clearReportDisplay();
    clearOverlay();
    capturedResult.hidden = true;
    lastFrameSignature = null;
    resetWorkflowSteps();
    setStepState("stepCapture", "is-active");

    if (cameraStream) {
        setTranslatedText(cameraMessage, "cameraReady");
        cameraPreview.scrollIntoView({ behavior: "smooth", block: "center" });
    } else {
        openScanner();
    }
}

/* ==================================
   IMAGE COMPRESSION BELOW 100 KB
================================== */

async function compressLeafImage(sourceCanvas) {
    if (!sourceCanvas.width || !sourceCanvas.height) {
        throw new Error("The image has no usable dimensions.");
    }

    let width = sourceCanvas.width;
    let height = sourceCanvas.height;

    // Cap initial dimensions so 12MP–48MP iPhone/Android photos do not exhaust
    // mobile Safari canvas memory during compression.
    const maxDimension = 1280;
    if (Math.max(width, height) > maxDimension) {
        const ratio = maxDimension / Math.max(width, height);
        width = Math.max(1, Math.round(width * ratio));
        height = Math.max(1, Math.round(height * ratio));
    }

    const maxSize = 100 * 1024;
    const qualities = [0.85, 0.75, 0.65, 0.55, 0.45, 0.35];

    while (Math.min(width, height) >= 224) {
        const canvas = document.createElement("canvas");
        canvas.width = width;
        canvas.height = height;
        canvas.getContext("2d").drawImage(sourceCanvas, 0, 0, width, height);

        for (const quality of qualities) {
            const blob = await new Promise(resolve => {
                canvas.toBlob(resolve, "image/jpeg", quality);
            });

            if (blob && blob.size <= maxSize) {
                return blob;
            }
        }

        width = Math.round(width * 0.8);
        height = Math.round(height * 0.8);
    }

    const fallbackCanvas = document.createElement("canvas");
    fallbackCanvas.width = Math.max(1, width);
    fallbackCanvas.height = Math.max(1, height);
    fallbackCanvas.getContext("2d").drawImage(
        sourceCanvas,
        0,
        0,
        fallbackCanvas.width,
        fallbackCanvas.height
    );
    for (const quality of [0.7, 0.5, 0.35]) {
        const fallbackBlob = await new Promise(resolve => {
            fallbackCanvas.toBlob(resolve, "image/jpeg", quality);
        });
        if (fallbackBlob && fallbackBlob.size <= maxSize) {
            return fallbackBlob;
        }
    }

    throw new Error("Unable to compress image below 100 KB.");
}

async function processCanvasAndAnalyze(sourceCanvas, filename) {
    setStepState("stepCapture", "is-done");
    setStepState("stepCompress", "is-active");
    setLoading(true, "capturing");

    capturedLeafBlob = await compressLeafImage(sourceCanvas);
    setStepState("stepCompress", "is-done");

    if (capturedImageURL) {
        URL.revokeObjectURL(capturedImageURL);
    }
    capturedImageURL = URL.createObjectURL(capturedLeafBlob);
    leafImage.src = capturedImageURL;

    const sizeKB = (capturedLeafBlob.size / 1024).toFixed(2);
    await sendFrameToBackend(capturedLeafBlob, filename, sizeKB, "/api/analyze", false);
}

/* ==================================
   SINGLE CAPTURE & UPLOAD
================================== */

async function captureLeaf() {
    if (isAnalyzing) return;
    if (!googleSessionToken) {
        setTranslatedText(cameraMessage, "loginRequired");
        return;
    }
    if (!cameraStream || !cameraPreview.videoWidth) {
        setTranslatedText(cameraMessage, "needCamera");
        return;
    }

    try {
        isAnalyzing = true;
        clearReportDisplay();
        clearOverlay();
        resetWorkflowSteps();
        capturedResult.hidden = true;
        setStepState("stepCapture", "is-active");

        captureCanvas.width = cameraPreview.videoWidth;
        captureCanvas.height = cameraPreview.videoHeight;
        captureCanvas.getContext("2d").drawImage(
            cameraPreview,
            0,
            0,
            captureCanvas.width,
            captureCanvas.height
        );

        await processCanvasAndAnalyze(captureCanvas, "leaf-camera.jpg");
    } catch (error) {
        console.error("Capture error:", error);
        setTranslatedText(cameraMessage, "imageCaptureFailed", { detail: error.message });
    } finally {
        isAnalyzing = false;
        setLoading(false);
    }
}

function triggerImageUpload() {
    if (isAnalyzing) return;
    if (!googleSessionToken) {
        setTranslatedText(document.getElementById("loginMessage"), "loginRequired");
        return;
    }
    if (leafFileInput) {
        leafFileInput.value = "";
        leafFileInput.click();
    }
}

async function handleImageUpload(event) {
    const file = event.target.files && event.target.files[0];
    if (!file || isAnalyzing) return;

    const allowedTypes = ["image/jpeg", "image/jpg", "image/png", "image/webp", "image/heic", "image/heif"];
    const hasAllowedMime = allowedTypes.includes(file.type) || file.type === "";
    if (!hasAllowedMime && !file.type.startsWith("image/")) {
        setTranslatedText(cameraMessage, "unsupportedFileType");
        return;
    }

    let objectUrl = null;
    try {
        stopMonitoring();
        isAnalyzing = true;
        clearReportDisplay();
        clearOverlay();
        resetWorkflowSteps();
        capturedResult.hidden = true;
        setStepState("stepCapture", "is-active");
        setLoading(true, "capturing");

        objectUrl = URL.createObjectURL(file);
        const img = await new Promise((resolve, reject) => {
            const image = new Image();
            image.onload = () => resolve(image);
            image.onerror = () => reject(new Error("Could not read selected image."));
            image.src = objectUrl;
        });

        captureCanvas.width = img.naturalWidth;
        captureCanvas.height = img.naturalHeight;
        captureCanvas.getContext("2d").drawImage(img, 0, 0);

        await processCanvasAndAnalyze(captureCanvas, file.name || "leaf-upload.jpg");
    } catch (error) {
        console.error("Upload error:", error);
        setTranslatedText(cameraMessage, "imageCaptureFailed", { detail: error.message });
    } finally {
        if (objectUrl) URL.revokeObjectURL(objectUrl);
        isAnalyzing = false;
        setLoading(false);
    }
}

/* ==================================
   SEND FRAME TO BACKEND
================================== */

async function sendFrameToBackend(blob, filename, sizeKB, endpoint, isLive) {
    if (!googleSessionToken) {
        setTranslatedText(cameraMessage, "loginRequired");
        return;
    }

    const formData = new FormData();
    formData.append("leaf_image", blob, filename);
    formData.append("session_token", googleSessionToken);
    if (signedInEmail) {
        formData.append("recipient_email", signedInEmail);
    }

    setStepState("stepLeafCheck", "is-active");
    if (!isLive) {
        setLoading(true, "uploading");
        clearTranslatedText(cameraMessage);
    }

    try {
        const response = await fetch(`${BACKEND_URL}${endpoint}`, {
            method: "POST",
            body: formData
        });

        let result = null;
        try {
            result = await response.json();
        } catch {
            result = null;
        }

        if (response.status === 401) {
            stopMonitoring();
            setStepState("stepLogin", "is-error");
            setTranslatedText(cameraMessage, "sessionExpired");
            return;
        }

        if (response.status === 422 && result && (result.status === "rejected" || result.status === "uncertain")) {
            clearOverlay();
            setStepState("stepLeafCheck", result.status === "rejected" ? "is-error" : "is-warn");

            latestReport = { type: result.status };
            latestEmailState = null;
            renderReport();

            if (isLive) {
                setMonitorStatus("monitorNoLeaf", "is-live");
            } else {
                setTranslatedText(cameraMessage, result.status === "rejected" ? "analysisRejected" : "analysisUncertain");
                capturedResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
            }
            return;
        }

        if (!response.ok) {
            setStepState("stepLeafCheck", "is-error");
            if (isLive) {
                setMonitorStatus("monitorError", "is-alert");
            } else if ([502, 503, 504].includes(response.status)) {
                setTranslatedText(cameraMessage, "serverStarting", { status: response.status });
            } else {
                cameraMessage.textContent = (result && result.message)
                    ? result.message
                    : translate("backendFailed");
            }
            return;
        }

        if (!result || result.ai_model === "not_connected") {
            setTranslatedText(cameraMessage, "screeningUnavailable");
            return;
        }

        setStepState("stepLeafCheck", "is-done");
        setStepState("stepDisease", result.disease_identified ? "is-done" : "is-warn");

        if (isLive || cameraStream) {
            drawDetectionBoxes(result.detections || []);
        }

        const lowerEmailMsg = (result.email_message || "").toLowerCase();
        if (result.email_status === "sent") {
            setStepState("stepReport", "is-done");
            latestEmailState = { key: "emailSent", variant: "is-sent" };
        } else if (result.email_status === "skipped_duplicate") {
            setStepState("stepReport", "is-done");
            latestEmailState = { key: "emailDuplicate", variant: "is-sent" };
        } else if (result.email_status === "failed") {
            setStepState("stepReport", "is-warn");
            if (lowerEmailMsg.includes("configure")) {
                latestEmailState = { key: "emailFailedConfig", variant: "is-failed" };
            } else if (lowerEmailMsg.includes("authentication")) {
                latestEmailState = { key: "emailFailedAuth", variant: "is-failed" };
            } else {
                latestEmailState = { key: "emailFailed", variant: "is-failed" };
            }
        } else {
            setStepState("stepReport", "is-done");
            latestEmailState = null;
        }

        latestReport = {
            type: "leaf",
            reportId: `LD-${new Date().toISOString().slice(0,10).replace(/-/g,"")}-${Math.random().toString(16).slice(2,10).toUpperCase()}`,
            sizeKB,
            leafConfidence: result.leaf_confidence,
            plant: result.plant,
            plantTa: result.plant_ta,
            diagnosis: result.prediction,
            diagnosisTa: result.prediction_ta,
            leafStatus: result.leaf_status || (result.is_healthy ? "Healthy" : "Diseased"),
            leafStatusTa: result.leaf_status_ta || (result.is_healthy ? "ஆரோக்கியமானது" : "நோய் பாதிப்பு"),
            confidence: result.confidence,
            lowConfidence: Boolean(result.low_confidence),
            diseaseIdentified: result.disease_identified !== false,
            isHealthy: Boolean(result.is_healthy),
            description: result.description || "",
            descriptionTa: result.description_ta || "",
            careTips: result.care_tips || [],
            careTipsTa: result.care_tips_ta || [],
            detectedAt: result.detected_at || new Date().toISOString().replace("T", " ").substring(0, 19)
        };

        renderReport();

        if (isLive) {
            if (!result.disease_identified) {
                setMonitorStatus("monitorLeafUnknown", "is-live");
            } else if (result.is_healthy) {
                setMonitorStatus("monitorLeafHealthy", "is-live");
            } else {
                setMonitorStatus("monitorLeafDiseased", "is-alert");
            }
        } else {
            setTranslatedText(cameraMessage, "analysisComplete");
            capturedResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
        }
    } catch (error) {
        console.error("Backend error:", error);
        setStepState("stepLeafCheck", "is-error");
        if (isLive) {
            setMonitorStatus("monitorError", "is-alert");
        } else {
            setTranslatedText(cameraMessage, "backendFailed");
        }
    }
}

/* ==================================
   PREMIUM REPORT ACTIONS
================================== */

function viewFullReport() {
    if (!latestReport || latestReport.type === "rejected" || latestReport.type === "uncertain") {
        setTranslatedText(cameraMessage, "noLeafDetected");
        return;
    }
    capturedResult.scrollIntoView({ behavior: "smooth", block: "start" });
}

function buildReportFormData() {
    if (!latestReport || latestReport.type !== "leaf" || !capturedLeafBlob) return null;
    const formData = new FormData();
    formData.append("leaf_image", capturedLeafBlob, "leaf-diagnosis.jpg");
    formData.append("session_token", googleSessionToken);
    if (signedInEmail) formData.append("recipient_email", signedInEmail);

    const status = latestReport.isHealthy
        ? (currentLanguage === "ta" ? "ஆரோக்கியமானது" : "Healthy")
        : (currentLanguage === "ta" ? "நோய் பாதிப்பு" : "Diseased");
    const disease = latestReport.diseaseIdentified
        ? (latestReport.isHealthy
            ? (currentLanguage === "ta" ? "இல்லை" : "None")
            : (currentLanguage === "ta" ? latestReport.diagnosisTa : latestReport.diagnosis))
        : translate("unableToIdentify");

    formData.append("status", status);
    formData.append("is_healthy", String(Boolean(latestReport.isHealthy)));
    formData.append("plant", currentLanguage === "ta" ? latestReport.plantTa : latestReport.plant);
    formData.append("disease", disease);
    formData.append("confidence", latestReport.isHealthy ? (latestReport.confidence || 0) : (latestReport.confidence || 0));
    formData.append("detected_at", latestReport.detectedAt || "");
    formData.append("report_id", latestReport.reportId || "");
    formData.append("description", currentLanguage === "ta" ? latestReport.descriptionTa : latestReport.description);
    formData.append("care_tips", JSON.stringify(currentLanguage === "ta" ? latestReport.careTipsTa : latestReport.careTips));
    formData.append("language", currentLanguage);
    return formData;
}

async function downloadPdfReport() {
    if (!googleSessionToken) return;
    const formData = buildReportFormData();
    if (!formData) {
        setTranslatedText(cameraMessage, "noLeafDetected");
        return;
    }
    setLoading(true, "analyzingImage");
    try {
        const response = await fetch(`${BACKEND_URL}/api/report/pdf`, {
            method: "POST",
            body: formData
        });
        if (!response.ok) {
            let errorMessage = "PDF report could not be generated.";
            try {
                const errData = await response.json();
                if (errData && errData.message) errorMessage = errData.message;
            } catch {
                // Keep default error message for non-JSON error responses.
            }
            throw new Error(errorMessage);
        }
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "leaf-doctor-diagnosis-report.pdf";
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
    } catch (error) {
        console.error("PDF report error:", error);
        cameraMessage.textContent = error.message;
    } finally {
        setLoading(false);
    }
}

async function sendGmailReport() {
    if (!googleSessionToken) return;
    const formData = buildReportFormData();
    if (!formData) {
        setTranslatedText(cameraMessage, "noLeafDetected");
        return;
    }
    setLoading(true, "analyzingImage");
    try {
        const response = await fetch(`${BACKEND_URL}/api/report/gmail`, {
            method: "POST",
            body: formData
        });
        let data = null;
        try {
            data = await response.json();
        } catch {
            data = null;
        }
        if (!response.ok) throw new Error((data && data.message) || "Email sending failed.");
        latestEmailState = { key: "emailSent", variant: "is-sent" };
        renderReport();
        setTranslatedText(cameraMessage, "emailSent");
    } catch (error) {
        console.error("Gmail report error:", error);
        cameraMessage.textContent = error.message;
    } finally {
        setLoading(false);
    }
}

const sidebarToggle = document.getElementById("sidebarToggle");
if (sidebarToggle) {
    sidebarToggle.addEventListener("click", () => {
        const mainContent = document.querySelector(".main-content");
        const collapsed = mainContent.classList.toggle("sidebar-collapsed");
        sidebarToggle.setAttribute("aria-expanded", String(!collapsed));
        sidebarToggle.textContent = collapsed ? "›" : "‹";
    });
}

window.viewFullReport = viewFullReport;
window.downloadPdfReport = downloadPdfReport;
window.sendGmailReport = sendGmailReport;

/* ==================================
   CLOSE CAMERA
================================== */

function closeScanner() {
    stopMonitoring();
    clearOverlay();

    stopCameraStream();

    if (capturedImageURL) {
        URL.revokeObjectURL(capturedImageURL);
        capturedImageURL = null;
    }

    capturedLeafBlob = null;
    lastFrameSignature = null;
    setLoading(false);
    clearReportDisplay();

    if (capturedResult) {
        capturedResult.hidden = true;
    }

    setTranslatedText(cameraMessage, "cameraClosed");
}

function stopCameraStream() {
    cameraRequestId += 1;

    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    if (cameraPreview) {
        cameraPreview.srcObject = null;
    }
}

/* ==================================
   GLOBAL FUNCTIONS
================================== */

window.openScanner = openScanner;
window.startMonitoring = startMonitoring;
window.stopMonitoring = stopMonitoring;
window.captureLeaf = captureLeaf;
window.triggerImageUpload = triggerImageUpload;
window.closeScanner = closeScanner;
window.scanAnotherLeaf = scanAnotherLeaf;
window.signOutGoogle = signOutGoogle;
window.closeScanModal = closeScanModal;
window.startCameraScan = startCameraScan;
window.startUploadScan = startUploadScan;

document.addEventListener("keydown", event => {
    if (event.key === "Escape") closeScanModal();
});

function closeOpenNavMenus() {
    document.querySelectorAll(".nav-group.open").forEach(group => {
        group.classList.remove("open");
        const toggle = group.querySelector(".nav-toggle");
        if (toggle) toggle.setAttribute("aria-expanded", "false");
    });
}

document.querySelectorAll(".nav-toggle").forEach(button => {
    button.addEventListener("click", event => {
        event.stopPropagation();
        const group = button.closest(".nav-group");
        const willOpen = !group.classList.contains("open");
        closeOpenNavMenus();
        if (willOpen) {
            group.classList.add("open");
            button.setAttribute("aria-expanded", "true");
        }
    });
});

document.addEventListener("click", event => {
    if (!event.target.closest(".sidebar")) {
        closeOpenNavMenus();
    }
});

function showHomePage() {
    stopMonitoring();
    stopCameraStream();
    if (scannerSection) scannerSection.hidden = true;
    const content = document.querySelector(".main-content-inner");
    if (content) content.classList.remove("page-view");
    document.querySelectorAll(".nav-level").forEach(item => item.classList.remove("nav-active"));
    const overview = document.querySelector('[data-page="home"].nav-level');
    if (overview) overview.classList.add("nav-active");
    document.querySelector("#home")?.scrollIntoView({ behavior: "smooth", block: "start" });
}

function showContentPage(pageId) {
    if (pageId !== "capturedResult") {
        stopMonitoring();
        stopCameraStream();
        if (scannerSection) scannerSection.hidden = true;
    }
    const content = document.querySelector(".main-content-inner");
    if (content) content.classList.add("page-view");
    if (pageId === "capturedResult") {
        const scanner = document.getElementById("scanner");
        if (scanner) scanner.hidden = false;
    }
    const target = document.getElementById(pageId);
    if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
}

document.querySelectorAll("[data-page]").forEach(button => {
    button.addEventListener("click", () => {
        closeOpenNavMenus();
        if (button.dataset.page === "home") {
            showHomePage();
            return;
        }
        showContentPage(button.dataset.page);
    });
});

document.querySelectorAll("[data-action]").forEach(button => {
    button.addEventListener("click", () => {
        closeOpenNavMenus();
        const action = button.dataset.action;
        if (action === "camera") startCameraScan();
        if (action === "upload") startUploadScan();
        if (action === "download") downloadPdfReport();
        if (action === "language") document.getElementById("languageSelect")?.focus();
    });
});

const heroContent = document.querySelector(".hero-content");
const heroVisual = document.querySelector(".hero-visual");
const heroSection = document.querySelector(".hero");
const reducedMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
if (heroContent && heroVisual && window.matchMedia("(pointer: fine)").matches && !reducedMotionQuery.matches) {
    let parallaxFrame = 0;
    let pointerX = 0;
    let pointerY = 0;
    heroSection?.addEventListener("mousemove", event => {
        pointerX = event.clientX;
        pointerY = event.clientY;
        if (parallaxFrame) return;
        parallaxFrame = requestAnimationFrame(() => {
            parallaxFrame = 0;
            if (document.hidden) return;
            const rect = heroSection.getBoundingClientRect();
            const x = (pointerX - rect.left) / rect.width - 0.5;
            const y = (pointerY - rect.top) / rect.height - 0.5;
            heroContent.style.transform = `translate3d(${x * 6}px, ${y * 6}px, 0) rotateY(${x * 1.8}deg)`;
            heroVisual.style.transform = `translate3d(${x * -10}px, ${y * -8}px, 0)`;
        });
    });
    heroSection?.addEventListener("mouseleave", () => {
        if (parallaxFrame) {
            cancelAnimationFrame(parallaxFrame);
            parallaxFrame = 0;
        }
        heroContent.style.transform = "";
        heroVisual.style.transform = "";
    });
}

document.addEventListener("visibilitychange", () => {
    document.body.classList.toggle("page-hidden", document.hidden);
});

window.addEventListener("pagehide", () => {
    stopMonitoring();
    stopCameraStream();
});
