# 00 · कॅफे सुरू करणे (Setup)

## 🎯 तुम्ही काय शिकाल
- Python ची योग्य आवृत्ती install आहे का ते तपासणे.
- कोर्ससाठी **virtual environment** तयार करणे आणि सुरू करणे.
- `pip` वापरून FastAPI आणि इतर packages install करणे.
- Uvicorn ने server चालवणे आणि interactive `/docs` पेज उघडणे.

## 📖 गोष्ट
Chotu ने एक छोटे दुकान भाड्याने घेतले आहे आणि Chai Café सुरू होणार आहे. पहिला कप चहा देण्यापूर्वी तीन गोष्टी लागतात: शेगडी (Python), एक खासगी स्वयंपाकघर जिथे इतर दुकानांचे सामान मिसळत नाही (virtual environment) आणि साहित्य (FastAPI आणि त्याचे सहायक). पुढील प्रत्येक मॉड्यूलची गोष्ट याच दुकानातून पुढे जाते, म्हणून हे एकदा नीट तयार करणे महत्त्वाचे आहे.

## 🎬 ॲनिमेशन: setup चा प्रवास
![Setup चा प्रवास](animation.svg)

## 👨‍🏫 चार टप्प्यांत setup
कमांड repository च्या मूळ फोल्डरमधून चालवा, म्हणजे ज्यात `requirements.txt` आहे त्या फोल्डरमधून.

### टप्पा 1 · Python तपासा
```bash
python3 --version
```
**समजावून सांगा:** FastAPI ला Python 3.10 किंवा नवीन आवृत्ती लागते. कोर्सचा कोड `str | None` असा type syntax वापरतो, जो जुन्या आवृत्त्यांमध्ये चालत नाही.

**करून पाहा:** आवृत्ती 3.10 पेक्षा जुनी असेल तर `python.org` वरून नवीन Python install करा आणि कमांड पुन्हा चालवा.

### टप्पा 2 · Virtual environment तयार करा
```bash
python3 -m venv .venv
```
**समजावून सांगा:** virtual environment म्हणजे Chotu चे खासगी स्वयंपाकघर. त्यात install केलेल्या packages चा इतर प्रोजेक्टवर परिणाम होत नाही, आणि इतर प्रोजेक्ट हे बिघडवू शकत नाहीत.

**करून पाहा:** नवीन तयार झालेला `.venv` फोल्डर पाहा. त्यात Python आणि `pip` ची स्वतःची प्रत आहे.

### टप्पा 3 · सुरू करा आणि packages install करा
```bash
source .venv/bin/activate
pip install -r requirements.txt
```
Windows वर `.venv\Scripts\activate` ने सुरू करा.

**समजावून सांगा:** activate केल्यावर terminal `.venv` मधील Python वापरतो. `requirements.txt` म्हणजे खरेदीची यादी, आणि `pip install -r` त्यातील सर्व काही एकाच वेळी आणतो.

**करून पाहा:** terminal ची ओळ आता `(.venv)` ने सुरू होईल. तसे नसेल तर environment सुरू झालेले नाही.

### टप्पा 4 · पहिला server चालवा
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
**समजावून सांगा:** `uvicorn` म्हणजे दुकानाचे मुख्य दार. `main:app` म्हणजे "`main.py` फाइलमधील `app` नावाचा object". `--reload` मुळे फाइल सेव्ह केली की server पुन्हा सुरू होतो.

**करून पाहा:** `http://127.0.0.1:8000/docs` उघडा. interactive पेज दिसले की कॅफे सुरू झाला 🎉

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| Python 3.10+ | कॅफेची शेगडी 🔥 |
| Virtual environment | Chotu चे खासगी स्वयंपाकघर 🍳 |
| `pip install -r requirements.txt` | एकाच यादीतून सर्व साहित्य खरेदी करणे 🛒 |
| Uvicorn | दुकानाचे मुख्य दार 🚪 |
| `/docs` | मेन्यू बोर्ड, जिथे प्रत्येक पदार्थ चाखून पाहता येतो 🪧 |

## 🔁 Setup चा प्रवाह
```mermaid
flowchart TD
    A[Python 3.10+ install करा] --> B[Virtual environment तयार करा]
    B --> C[ते सुरू करा]
    C --> D[pip install -r requirements.txt]
    D --> E[uvicorn चालवा]
    E --> F[/docs उघडा 🎉]
```

## 🧩 तुम्ही ऐकणार असलेले शब्द
| शब्द | रोजचे चित्र | तांत्रिक अर्थ |
|---|---|---|
| FastAPI | वेटर | API बनवण्यासाठी Python web framework |
| Uvicorn | दुकानाचे मुख्य दार | तुमचा FastAPI app चालवणारा server |
| Endpoint | मेन्यूमधील एक पदार्थ | URL आणि HTTP method, उदा. `GET /drinks` |
| JSON | ऑर्डरची चिठ्ठी | डेटाचे text स्वरूप: `{"name": "Chai"}` |

## ✅ तपासणी
installation नीट झाले असेल तर यापैकी कोणतीही कमांड आवृत्तीचा क्रमांक दाखवते:
```bash
fastapi --version
python -c "import fastapi; print(fastapi.__version__)"
```

## 🧪 स्वतः करून पाहा
1. `deactivate` ने environment बंद करा, मग ते पुन्हा सुरू करा.
2. environment च्या आत आणि बाहेर `pip list` चालवा आणि निकालांची तुलना करा.
3. दुसऱ्या मॉड्यूलच्या फोल्डरमधून server चालवा, उदा. `02_get_requests`, आणि त्याचा `/docs` उघडा.

## 🎯 प्रश्नमंजुषा
1. virtual environment का वापरावे? *(प्रत्येक प्रोजेक्टचे packages वेगळे राहतात)*
2. `uvicorn` कमांडमध्ये `main:app` म्हणजे काय? *(`main.py` मधील `app` object)*
3. `--reload` काय करतो? *(फाइल सेव्ह केल्यावर server पुन्हा सुरू करतो)*
