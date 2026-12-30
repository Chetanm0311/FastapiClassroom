# 01 · पहिला ग्राहक म्हणाला "चहा!" (Hello FastAPI)

## 🎯 तुम्ही काय शिकाल
- एक FastAPI application आणि तुमचा पहिला **endpoint** बनवणे.
- `uvicorn` ने development server सुरू करणे.
- दुसरा route जोडणे आणि server आपोआप reload होताना पाहणे.
- `/docs` वर मोफत interactive documentation उघडणे.

## 📖 गोष्ट
Chotu ने नुकतेच Chai Café सुरू केले आहे. पहिला ग्राहक आत येतो आणि हाक मारतो, "चहा!". café ने उत्तर दिले पाहिजे. ही एक हाक आणि एक उत्तर म्हणजेच तुमचा पहिला **endpoint**.

पुढील मॉड्यूलमध्ये Chotu चे café या एका अभिवादनापासून वाढत जाऊन पूर्ण ऑर्डर सिस्टम होईल.

## 🎬 ॲनिमेशन 1: गोष्टीतील प्रसंग
![पहिला ग्राहक](story-scene.svg)

## 🎬 ॲनिमेशन 2: request चा प्रवास
![Request चा प्रवाह](animation.svg)

## 🎬 ॲनिमेशन 3: कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 ॲप तीन टप्प्यांत बनवा
प्रत्येक टप्पा विद्यार्थ्यांसोबत एकत्र टाइप करा. कॉपी-पेस्ट करू नका.

### टप्पा 1 · सर्वात छोटा API
```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Welcome to Chai Café ☕"}
```
**समजावून सांगा:** `app` म्हणजे आपले café. `@app.get("/")` हा दुकानाबाहेरचा दिशादर्शक फलक आहे: client ने `/` वर `GET` request पाठवली की FastAPI त्याखालील function चालवतो. परत केलेला `dict` म्हणजे वाढलेले ताट, आणि FastAPI त्याचे JSON करतो.

### टप्पा 2 · Server सुरू करा
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
**समजावून सांगा:** `main:app` म्हणजे "`main.py` फाइलमधील `app` object". फाइल सेव्ह केली की `--reload` server आपोआप पुन्हा सुरू करतो.

**करून पाहा:** browser मध्ये `http://127.0.0.1:8000/` आणि `http://127.0.0.1:8000/docs` उघडा.

### टप्पा 3 · दुसरा route जोडा
```python
@app.get("/about")
def about():
    return {"name": "Chai Café", "open": "7am - 10pm", "owner": "Chotu"}
```
**समजावून सांगा:** प्रत्येक route एक decorator आणि एक function मिळून बनतो. FastAPI हे सर्व एकाच `app` मध्ये ठेवतो.

**करून पाहा:** फाइल सेव्ह करा आणि `http://127.0.0.1:8000/about` उघडा. server पुन्हा सुरू करावा लागला नाही. 😎

> संपूर्ण चालणारी आवृत्ती `main.py` मध्ये आहे. त्यात app ला `title` आणि `description` देखील दिले आहेत, जे `/docs` मध्ये दिसतात.

### 😅 नेहमीच्या चुका
| Error | अर्थ | उपाय |
|---|---|---|
| `Error loading ASGI app` | server चुकीच्या फोल्डरमधून सुरू केला | आधी `cd 01_hello_fastapi` चालवा |
| `Not Found` | URL चुकीचा आहे | `/` किंवा `/about` वापरून पाहा |
| काही बदल दिसत नाही | फाइल सेव्ह केलेली नाही | `Cmd+S` (किंवा `Ctrl+S`) दाबा |

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `app = FastAPI()` | स्वतः café ☕ |
| `@app.get("/")` | दुकानाबाहेरचा दिशादर्शक फलक 🪧 |
| decorator खालील function | ऑर्डर सांभाळणारा आचारी 👨‍🍳 |
| परत केलेला `dict` | वाढलेले ताट; FastAPI त्याचे JSON करते 🍽️ |
| `--reload` | प्रत्येक बदलानंतर café आपोआप पुन्हा उघडते |
| `/docs` | मोफत interactive documentation (Swagger UI) |

## 🔁 Request चा प्रवाह
```mermaid
sequenceDiagram
    participant Customer as ग्राहक
    participant FastAPI
    Customer->>FastAPI: GET /
    FastAPI->>FastAPI: read_root() चालवतो
    FastAPI-->>Customer: {"message": "Welcome to Chai Café ☕"}
```

## ▶️ चालवून पाहा
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
नंतर उघडा:
- `http://127.0.0.1:8000/` तुमच्या JSON response साठी.
- `http://127.0.0.1:8000/docs` interactive documentation (Swagger UI) साठी.
- `http://127.0.0.1:8000/redoc` तेच documentation वेगळ्या रूपात पाहण्यासाठी.

## ✍️ सराव: स्वतः लिहा (e-commerce)
Classroom (`http://127.0.0.1:9000`) मध्ये या मॉड्यूलचा **✍️ Exercise** tab उघडा. थीम DesiKart नावाचे ऑनलाइन स्टोअर आहे, आणि तुम्ही त्याचे पहिले route लिहिता. editor मध्ये कोड लिहा, **▶ Run tests** दाबा आणि ✅/❌ निकाल वाचा.

| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `GET /` वर स्वागत संदेश | तुमचा पहिला route |
| 2 | एक `/about` पान | dict परत देणे |
| 3 | `/deals` ची यादी आणि `/health` | यादी परत देणे, अनेक route |

अडल्यास 💡 Hint पाहा, आणि शेवटी 👀 Solution. editor खालील **🔍 Try** बॉक्समध्ये तुम्ही तुमच्या कोडला कोणतीही request पाठवू शकता.

## 🧪 स्वतः करून पाहा
1. संदेश बदला आणि फाइल सेव्ह करा. browser refresh करा.
2. `/about` route बदला, म्हणजे तो café चा सुट्टीचा दिवसही परत देईल.
3. एक route `def` ने आणि दुसरा `async def` ने लिहा. दोन्ही चालतात. सध्या `def` वापरा.

## 🎯 प्रश्नमंजुषा
1. `--reload` काय करतो? *(फाइल सेव्ह केली की server आपोआप पुन्हा सुरू करतो)*
2. मोफत documentation कोणत्या URL वर मिळते? *(`/docs`)*
3. तुमच्या function ने परत केलेल्या `dict` चे FastAPI काय करतो? *(त्याचे JSON करतो)*
