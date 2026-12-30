# 00 · कैफ़े खोलना (Setup)

## 🎯 आप क्या सीखेंगे
- जाँचना कि Python का सही संस्करण installed है या नहीं।
- कोर्स के लिए **virtual environment** बनाना और चालू करना।
- `pip` से FastAPI और बाकी packages install करना।
- Uvicorn से server चलाना और interactive `/docs` पेज खोलना।

## 📖 कहानी
Chotu ने एक छोटी दुकान किराये पर ली है और Chai Café खुलने वाला है। पहला कप चाय परोसने से पहले तीन चीज़ें चाहिए: चूल्हा (Python), एक निजी रसोई जहाँ दूसरी दुकानों का सामान न मिले (virtual environment) और सामग्री (FastAPI और उसके सहायक)। आगे के हर मॉड्यूल की कहानी इसी दुकान से चलती है, इसलिए इसे एक बार ठीक से तैयार करना ज़रूरी है।

## 🎬 ऐनिमेशन: setup की यात्रा
![Setup की यात्रा](animation.svg)

## 👨‍🏫 चार चरणों में setup
कमांड repository के मूल फ़ोल्डर से चलाएँ, यानी उस फ़ोल्डर से जिसमें `requirements.txt` है।

### चरण 1 · Python जाँचें
```bash
python3 --version
```
**समझाइए:** FastAPI को Python 3.10 या नया संस्करण चाहिए। कोर्स का कोड `str | None` जैसा type syntax इस्तेमाल करता है, जो पुराने संस्करणों में नहीं चलता।

**करके देखें:** संस्करण 3.10 से पुराना हो, तो `python.org` से नया Python install करें और कमांड फिर चलाएँ।

### चरण 2 · Virtual environment बनाएँ
```bash
python3 -m venv .venv
```
**समझाइए:** virtual environment Chotu की निजी रसोई है। इसके अंदर install किए गए packages दूसरे प्रोजेक्ट पर असर नहीं डालते, और दूसरे प्रोजेक्ट इसे बिगाड़ नहीं सकते।

**करके देखें:** नए बने `.venv` फ़ोल्डर को देखें। उसमें Python और `pip` की अपनी प्रति है।

### चरण 3 · चालू करें और packages install करें
```bash
source .venv/bin/activate
pip install -r requirements.txt
```
Windows पर `.venv\Scripts\activate` से चालू करें।

**समझाइए:** activate करने से terminal `.venv` वाला Python इस्तेमाल करता है। `requirements.txt` ख़रीदारी की सूची है, और `pip install -r` उसकी हर चीज़ एक बार में ले आता है।

**करके देखें:** terminal की पंक्ति अब `(.venv)` से शुरू होगी। न हो, तो environment चालू नहीं है।

### चरण 4 · पहला server चलाएँ
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
**समझाइए:** `uvicorn` दुकान का मुख्य दरवाज़ा है। `main:app` का मतलब है "`main.py` फ़ाइल में `app` नाम का object"। `--reload` हर बार फ़ाइल सेव करने पर server को दोबारा शुरू कर देता है।

**करके देखें:** `http://127.0.0.1:8000/docs` खोलें। interactive पेज दिख जाए, तो कैफ़े खुल गया 🎉

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| Python 3.10+ | कैफ़े का चूल्हा 🔥 |
| Virtual environment | Chotu की निजी रसोई 🍳 |
| `pip install -r requirements.txt` | एक ही सूची से सारी सामग्री ख़रीदना 🛒 |
| Uvicorn | दुकान का मुख्य दरवाज़ा 🚪 |
| `/docs` | मेन्यू का बोर्ड, जहाँ हर व्यंजन आज़माया जा सकता है 🪧 |

## 🔁 Setup का प्रवाह
```mermaid
flowchart TD
    A[Python 3.10+ install करें] --> B[Virtual environment बनाएँ]
    B --> C[उसे चालू करें]
    C --> D[pip install -r requirements.txt]
    D --> E[uvicorn चलाएँ]
    E --> F[/docs खोलें 🎉]
```

## 🧩 जो शब्द आप सुनेंगे
| शब्द | रोज़मर्रा की तस्वीर | तकनीकी अर्थ |
|---|---|---|
| FastAPI | वेटर | API बनाने के लिए Python web framework |
| Uvicorn | दुकान का मुख्य दरवाज़ा | वह server जो आपका FastAPI app चलाता है |
| Endpoint | मेन्यू की एक चीज़ | URL और HTTP method, जैसे `GET /drinks` |
| JSON | ऑर्डर की पर्ची | डेटा का text रूप: `{"name": "Chai"}` |

## ✅ जाँच
installation सही हुआ हो, तो इनमें से कोई भी कमांड संस्करण की संख्या दिखाती है:
```bash
fastapi --version
python -c "import fastapi; print(fastapi.__version__)"
```

## 🧪 खुद करके देखें
1. `deactivate` से environment बंद करें, फिर उसे दोबारा चालू करें।
2. environment के अंदर और बाहर `pip list` चलाएँ और नतीजों की तुलना करें।
3. किसी दूसरे मॉड्यूल के फ़ोल्डर से server चलाएँ, जैसे `02_get_requests`, और उसका `/docs` खोलें।

## 🎯 प्रश्नोत्तरी
1. virtual environment क्यों इस्तेमाल करें? *(हर प्रोजेक्ट के packages अलग रहते हैं)*
2. `uvicorn` कमांड में `main:app` का क्या मतलब है? *(`main.py` के अंदर का `app` object)*
3. `--reload` क्या करता है? *(फ़ाइल सेव करने पर server दोबारा शुरू करता है)*
