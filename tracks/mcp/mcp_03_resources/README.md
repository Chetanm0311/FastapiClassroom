# 03 · Resources: padhne layak data 📚

## 📖 Story
DesiKart ki return policy ek lamba text hai. Isko tool bana do? Par ye koi **kaam** nahi, bas **padhne ki cheez** hai. Aur 1000 products ke 1000 tools banana bekaar hai.
**Resource** ye sab sambhalta hai: har cheez ka ek **address (URI)**, jaise ek library ki kitaabon ke number. App (ya user) chunta hai ki kaunsi kitaab padhni hai. 📖

### 😄 Funny scene
![Library](story-scene.svg)

### 📚 Resource ka flow
![Resource flow](animation.svg)

## 🧠 Concept
| | Tool | Resource |
|---|---|---|
| Kya hai | **kaam** (function) | **data** (text/blob) |
| Kaun chunta hai | **model** | **app / user** |
| Side effect? | ho sakta hai | nahi hona chahiye (sirf padhna) |
| Example | `check_stock(name)` | `shop://policy/returns` |

```python
@mcp.resource("shop://policy/returns")             # fixed URI
def returns_policy() -> str:
    return "7 din mein return..."

@mcp.resource("shop://product/{product_id}")        # TEMPLATE: {product_id} URI se aata hai
def product(product_id: int) -> str:
    ...
```
### URI ka dhancha
`shop://product/7` → **scheme** `shop`, **path** `product/7`. Scheme tum khud chuno (`shop://`, `notes://`, `file://`).

| Method | Kaam |
|---|---|
| `resources/list` | fixed resources ki list |
| `resources/templates/list` | `{...}` wale templates |
| `resources/read` | ek URI padho: `contents: [{uri, mimeType, text}]` |

> Galat URI par **JSON-RPC error** aata hai (resource mila hi nahi), `isError` wala result nahi: ye tool se alag hai.

```mermaid
sequenceDiagram
    participant A as App
    participant S as Server
    A->>S: resources/list
    S-->>A: [shop://policy/returns, ...]
    A->>S: resources/read {uri: shop://product/7}
    S-->>A: contents: [{text: "Wireless Mouse ..."}]
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: fixed resource, template (`shop://product/1` aur `/4`), aur galat URI par error.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `parse_uri(uri)` | scheme aur path |
| 2 | `match_template(template, uri)` | `{pid}` ki value nikalna |
| 3 | `resource_contents(uri, text, mime)` | `resources/read` ka jawab |

## 🧩 Micro Project
**📄 Store Policies**: resources aur template likho, Inspector mein **📖 Read** dabake dekho.

## 🎯 Quiz
1. Resource mein side effect kyun nahi? *(app kuch bhi padh sakti hai: bina user ki jaankari ke kuch badalna nahi chahiye)*
2. Template ka fayda? *(ek rule se saare products)*
3. Resource aur Tool kab alag? *(padhna = resource, kaam karna = tool)*
