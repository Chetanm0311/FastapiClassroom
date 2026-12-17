# 04 · Prompts: ready-made sawaal 💬

## 📖 Story
Seller roz wahi likhta hai: *"Order 1042 ka summary likho: items, total, status. Pehle tools se data lao."* Har baar type karna thakaane wala hai. 😩
**Prompt** = server ka diya hua **template**: user ek **command** ki tarah chunta hai (jaise `/order_summary`), `order_id` bharta hai, aur poora sahi-likha sawaal model ko chala jata hai.

### 😄 Funny scene
![Ready-made sawaal](story-scene.svg)

### 💬 Prompt ka flow
![Prompt flow](animation.svg)

## 🧠 Concept
```python
@mcp.prompt()
def order_summary(order_id: int) -> str:
    """Order ka summary likhwane ka prompt."""
    return f"Order {order_id} ka summary likho: items, total, status."
```
| Method | Kaam |
|---|---|
| `prompts/list` | kaun-kaun se prompts, kaunse arguments |
| `prompts/get` | arguments bharke **messages** mangao |

`prompts/get` ka jawab: **messages ki list**:
```json
{"messages": [{"role": "user", "content": {"type": "text", "text": "Order 1042 ka summary likho..."}}]}
```
### Teen primitive ka control (yaad rakho)
| Primitive | Kaun chunta hai |
|---|---|
| 🔧 Tool | **Model** |
| 📄 Resource | **App** |
| 💬 Prompt | **User** |

> Prompt khud **kuch nahi karta**: wo sirf model ke liye likha hua template hai. Accha prompt model ko bolta hai *kaun se tools use karo*.

```mermaid
sequenceDiagram
    participant U as User
    participant H as Host UI
    participant S as Server
    U->>H: /order_summary order_id=1042
    H->>S: prompts/get
    S-->>H: messages [user: "Order 1042 ka summary..."]
    H->>H: messages model ko bhejo
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: `prompts/list`, phir `order_summary` ko `order_id` bharke maango, aur raw JSON dekho.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `prompt_arguments(template)` | `{naam}` dhundna |
| 2 | `render_prompt(template, **args)` | bharna, missing par saaf error |
| 3 | `to_messages(text, role)` | `messages` ka shape |

## 🧩 Micro Project
**💬 Prompt Library**: apne prompts likho, Inspector mein **▶ Get** dabao.

## 🎯 Quiz
1. Prompt kaun chunta hai? *(user)*
2. Prompt aur Tool mein farak? *(prompt template hai, kuch chalata nahi; tool kaam chalata hai)*
3. `prompts/get` kya deta hai? *(messages ki list)*
