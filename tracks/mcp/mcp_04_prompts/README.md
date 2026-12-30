# 04 · Prompts: Ready-Made Requests 💬

## 🎯 What you will learn
- Explain what an MCP **prompt** is and who chooses it.
- Define a prompt with `@mcp.prompt()` and an argument.
- Use `prompts/list` and `prompts/get`, and read the `messages` reply.
- Compare who controls each primitive: tool, resource, prompt.

## 📖 Story
Every day the DesiKart seller types the same request: *"Write a summary of order 1042: items, total, status. Fetch the data with the tools first."* Typing it again and again is tiring. 😩

A **prompt** is a **template** provided by the server. The user picks it like a **command** (for example `/order_summary`), fills in `order_id`, and the complete, well-written request is sent to the model.

### 😄 Funny scene
![Ready-made request](story-scene.svg)

## 🎬 Animations
### Animation 1: How a prompt is used
![Prompt flow](animation.svg)

### Animation 2: The code, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building a prompt in three stages
Type each stage live and check it in the MCP Inspector before moving on.

### Stage 1 · The smallest prompt
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.prompt()
def order_summary(order_id: int) -> str:
    """A prompt that asks for an order summary."""
    return f"Write a summary of order {order_id}: items, total, status."
```
**Explain:** `@mcp.prompt()` registers the function as a prompt. The type-hinted argument becomes a field the user must fill in. The returned string becomes the text of the message.

**Try it:** run `prompts/list` and check that `order_summary` shows the argument `order_id`.

### Stage 2 · Fetch the messages
Call `prompts/get` with the arguments. The reply is a **list of messages**:
```json
{
  "messages": [
    {"role": "user", "content": {"type": "text", "text": "Write a summary of order 1042..."}}
  ]
}
```
**Explain:** the server does not call the model. It only returns the messages. The host sends them to the model.

**Try it:** press **▶ Get** in the Inspector with `order_id=1042` and read the raw JSON.

### Stage 3 · Guide the model toward tools
```python
@mcp.prompt()
def order_summary(order_id: int) -> str:
    """A prompt that asks for an order summary."""
    return (
        f"Write a summary of order {order_id}: items, total amount and current status. "
        "Fetch the data with the necessary tools first."
    )
```
**Explain:** a good prompt tells the model **which tools to use**. That makes the answer more reliable.

## 🧠 Key takeaways
| Method | Purpose |
|---|---|
| `prompts/list` | Which prompts exist and which arguments they take |
| `prompts/get` | Fill in the arguments and receive the **messages** |

### Who controls each primitive (remember this)
| Primitive | Who chooses it |
|---|---|
| 🔧 Tool | **Model** |
| 📄 Resource | **App** |
| 💬 Prompt | **User** |

> A prompt **does nothing by itself**. It is only a template written for the model.

## 🔁 Flow
```mermaid
sequenceDiagram
    participant U as User
    participant H as Host UI
    participant S as Server
    U->>H: /order_summary order_id=1042
    H->>S: prompts/get
    S-->>H: messages [user: "Write a summary of order 1042..."]
    H->>H: Send the messages to the model
```

## ▶️ Run it
Open the **▶ Demo** tab of this module in the Classroom. It runs `prompts/list`, requests `order_summary` with an `order_id`, and prints the raw JSON. To run it from a terminal:
```bash
cd tracks/mcp/mcp_04_prompts
python demo.py
```

## ✍️ Practice (✍️ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `prompt_arguments(template)` | Finding the `{name}` placeholders |
| 2 | `render_prompt(template, **args)` | Filling in values, with a clear error when one is missing |
| 3 | `to_messages(text, role)` | The shape of `messages` |

## 🧪 Try it yourself: Micro Project
**💬 Prompt Library:** write your own prompts in the Lab, then press **▶ Get** in the MCP Inspector.

## 🎯 Quiz
1. Who chooses a prompt? *(The user.)*
2. What is the difference between a prompt and a tool? *(A prompt is a template and runs nothing; a tool performs an action.)*
3. What does `prompts/get` return? *(A list of messages.)*
