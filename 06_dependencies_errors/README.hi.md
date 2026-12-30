# 06 · सख़्त मैनेजर (Dependencies, Errors और Status Codes)

## 🎯 आप क्या सीखेंगे
- दोबारा इस्तेमाल होने वाली जाँचों को **dependency** के रूप में लिखना और `Depends` से जोड़ना।
- `Query` से query parameters की validation करना और `Header` से request header पढ़ना।
- ऐसा गेट बनाना जो endpoint को बचाए और `401` लौटाए।
- अपना exception बनाना और उसे दोस्ताना response में बदलना।
- हर स्थिति के लिए सही **status code** चुनना।

## 📖 कहानी
Chai Café में भीड़ बढ़ गई है और Chotu ने **मैनेजर शर्मा** को रखा है। रसोई में किसी को घुसने देने से पहले शर्मा जी कुछ जाँचें करते हैं:
1. "क्या आपके पास staff की चाबी है?" → header जाँचने वाली **dependency**।
2. "आप पन्ना -3 माँग रहे हैं?" → pagination को सही करने वाली **dependency**।
3. "जला हुआ टोस्ट? वह मेन्यू में नहीं है!" → एक सही **error response**।

**Dependency** ऐसा कोड है जो दोबारा इस्तेमाल हो सकता है और आपके endpoint से *पहले* चलता है। एक बार लिखें और हर जगह इस्तेमाल करें।

## 🎬 ऐनिमेशन 1: मैनेजर का गेट
![मैनेजर का गेट](story-scene.svg)

## 🎬 ऐनिमेशन 2: गेटों से गुज़रता प्रवाह
![Dependency के गेट](animation.svg)

## 🎬 ऐनिमेशन 3: Dependency, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 कोड चार चरणों में बनाएँ
हर चरण विद्यार्थियों के साथ लाइव टाइप करें और आगे बढ़ने से पहले `/docs` में आज़माएँ।

### चरण 1 · पहली dependency: pagination
```python
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query

app = FastAPI()

DRINKS = {
    1: "Masala Chai",
    2: "Cold Coffee",
    3: "Lemon Soda",
    4: "Filter Coffee",
    5: "Green Tea",
}


def pagination(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> dict[str, int]:
    return {"skip": skip, "limit": limit}


Page = Annotated[dict[str, int], Depends(pagination)]


@app.get("/drinks")
def list_drinks(page: Page):
    items = [{"id": drink_id, "name": name} for drink_id, name in DRINKS.items()]
    return items[page["skip"] : page["skip"] + page["limit"]]
```
**समझाइए:** `pagination` एक छोटा सहायक है जो endpoint से पहले चलता है। `Depends` कहता है: "पहले इसे चलाओ और जो मिले वह मुझे दो।" `Annotated` type और dependency को साथ रखता है, इसलिए function का signature साफ़ रहता है।

**करके देखें:** `/drinks?skip=2&limit=2` खोलें, फिर `/drinks?limit=500` खोलकर `422` error देखें।

### चरण 2 · Staff की चाबी की जाँच
```python
STAFF_KEY = "chai123"


def require_staff(x_staff_key: Annotated[str | None, Header()] = None) -> None:
    if x_staff_key != STAFF_KEY:
        raise HTTPException(status_code=401, detail="Staff only! Show your key 🔑")
```
**समझाइए:** यह गेट है। header में सही चाबी न मिले, तो dependency यहीं `401` उठा देती है और endpoint चलता ही नहीं। FastAPI `x_staff_key` को `x-staff-key` header से पढ़ता है।

### चरण 3 · गेट को endpoint पर लगाएँ
```python
@app.delete("/drinks/{drink_id}", status_code=204, dependencies=[Depends(require_staff)])
def delete_drink(drink_id: int):
    if drink_id not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    del DRINKS[drink_id]
```
**समझाइए:** गेट एक बार लिखें और जिस endpoint को ज़रूरत हो, उस पर लगा दें। जब endpoint को जाँच चाहिए पर उसका लौटाया मान नहीं, तब `dependencies=[...]` इस्तेमाल होता है।

**करके देखें:** `/docs` में बिना header के DELETE चलाएँ, `401` मिलेगा। header `x-staff-key: chai123` जोड़ें, तो `204` मिलेगा।

### चरण 4 · अपना error बनाएँ
```python
from fastapi import Request
from fastapi.responses import JSONResponse


class BurntToastError(Exception):
    def __init__(self, item: str):
        self.item = item


@app.exception_handler(BurntToastError)
def burnt_toast_handler(request: Request, exc: BurntToastError):
    return JSONResponse(
        status_code=418,
        content={"message": f"'{exc.item}'? We don't serve that. The toaster is on strike 🍞🔥"},
    )


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: str):
    if drink_id == "burnt-toast":
        raise BurntToastError(drink_id)
    if not drink_id.isdigit() or int(drink_id) not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    return {"id": int(drink_id), "name": DRINKS[int(drink_id)]}
```
**समझाइए:** अपना exception कोड में कहीं भी उठाएँ। registered handler उसे एक जैसे JSON response में बदल देता है, इसलिए endpoint में response बनाने का ब्योरा नहीं आता।

**करके देखें:** `/drinks/burnt-toast` खोलें और `418` का जवाब पढ़ें।

> पूरा चलने योग्य कोड `main.py` में है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `Depends(f)` | endpoint से पहले का **गेट** 🚪 |
| `Header()` | वह टिकट जो ग्राहक **जेब में** लाता है |
| `401` | "आप **कौन** हैं?" |
| `403` | "आपको जानता हूँ, पर **अंदर जाना मना है**" |
| `exception_handler` | आपका अपना **error का बोर्ड** 🪧 |

## 🔁 Request का प्रवाह
```mermaid
flowchart TD
    R[Request] --> D1[Depends: pagination]
    R --> D2[Depends: require_staff]
    D2 -->|गलत चाबी| E[401 Unauthorized]
    D2 -->|सही चाबी| F[Endpoint चलता है]
    D1 --> F
    F -->|नहीं मिला| E2[404]
    F -->|ठीक| OK[200 / 201]
```

## 🧩 Status code की तालिका
| Code | नाम | कैफ़े की भाषा में अर्थ |
|---|---|---|
| 200 | OK | यह लीजिए आपकी चाय |
| 201 | Created | ऑर्डर दर्ज हो गया |
| 204 | No Content | काम हो गया, लौटाने को कुछ नहीं |
| 400 | Bad Request | आपका ऑर्डर समझ नहीं आया |
| 401 | Unauthorized | आप कौन हैं? |
| 403 | Forbidden | आपको जानता हूँ, पर यह सिर्फ़ staff के लिए है |
| 404 | Not Found | यह हमारे पास नहीं है |
| 409 | Conflict | यह पहले से मौजूद है |
| 422 | Unprocessable | आपके ऑर्डर के कुछ फ़ील्ड गलत हैं (FastAPI अपने आप देता है) |
| 500 | Server Error | रसोई में आग लग गई 🔥 (हमारी गलती) |

## ▶️ चलाकर देखें
```bash
cd 06_dependencies_errors
uvicorn main:app --reload
```
`/docs` में `DELETE` के लिए header `x-staff-key: chai123` चाहिए। header के साथ और बिना header के, दोनों आज़माएँ।

## ✍️ अभ्यास: खुद लिखें (e-commerce)
Classroom (`http://127.0.0.1:9000`) में इस मॉड्यूल का **✍️ Exercise** tab खोलें। विषय: pagination, admin गेट, अपना error और मौजूदा user। editor में कोड लिखें, **▶ Run tests** दबाएँ और ✅/❌ नतीजे पढ़ें।

| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | Pagination dependency | `Depends`, `Query` |
| 2 | Admin key का गेट (401) | `Header` |
| 3 | `OutOfStockError` (409) | `exception_handler` |
| 4 | `get_current_user` | एक dependency, कई route |

अटक जाएँ तो 💡 Hint देखें, और आख़िर में 👀 Solution। editor के नीचे **🔍 Try** box में आप अपने कोड को किसी भी request से चला सकते हैं।

## 🧪 खुद करके देखें
1. `GET /drinks?skip=2&limit=2` चलाएँ, फिर `limit=500` (422)।
2. बिना चाबी के DELETE (401), गलत चाबी के साथ (401) और `chai123` के साथ (204) चलाएँ।
3. `GET /drinks/burnt-toast` चलाकर अपना error शुरू करें।
4. एक दूसरी dependency जोड़ें जो हर request का path log करे।

## 🎯 प्रश्नोत्तरी
1. `Depends` क्या करता है? *(endpoint से पहले दोबारा इस्तेमाल होने वाला कोड चलाता है)*
2. 401 या 403: server को पता नहीं कि आप कौन हैं? *(401)*
3. 401 या 403: server आपको जानता है पर आपको अनुमति नहीं है? *(403)*
