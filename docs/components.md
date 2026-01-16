# GUI Components

The GUI Agent can generate the following dynamic UI components.

## Component Types

### Text

Display text content with optional styling.

```json
{
  "type": "text",
  "id": "text-1",
  "props": {
    "content": "Welcome to Aware",
    "variant": "title"
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `content` | string | Text to display |
| `variant` | "title" \| "subtitle" \| "body" | Text style |

---

### Card

Information card with title, value, and optional trend indicator.

```json
{
  "type": "card",
  "id": "card-1",
  "props": {
    "title": "IBM",
    "subtitle": "International Business Machines",
    "value": "$187.42",
    "change": "+2.34 (1.26%)",
    "trend": "up",
    "variant": "metric"
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `title` | string | Card title |
| `subtitle` | string | Optional subtitle |
| `value` | string | Main value display |
| `change` | string | Change indicator |
| `content` | string | Body content |
| `trend` | "up" \| "down" \| "neutral" | Trend direction |
| `variant` | "default" \| "metric" \| "hero" | Card style |

---

### Chart

Data visualization charts powered by Recharts.

```json
{
  "type": "chart",
  "id": "chart-1",
  "props": {
    "chartType": "line",
    "title": "IBM Stock Price - 3 Month",
    "data": {
      "labels": ["Jan", "Feb", "Mar"],
      "datasets": [{
        "label": "Close Price",
        "data": [180, 185, 190],
        "borderColor": "#3b82f6"
      }]
    }
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `chartType` | "line" \| "bar" \| "pie" \| "area" \| "candlestick" | Chart type |
| `title` | string | Chart title |
| `data` | ChartData | Chart.js compatible data |
| `options` | object | Chart.js options |

---

### Table

Tabular data display.

```json
{
  "type": "table",
  "id": "table-1",
  "props": {
    "title": "Stock Comparison",
    "columns": ["Ticker", "Price", "Change %"],
    "rows": [
      ["IBM", "$187.42", "+1.26%"],
      ["AAPL", "$243.85", "-0.49%"],
      ["GOOGL", "$192.18", "+1.83%"]
    ]
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `title` | string | Table title |
| `columns` | string[] | Column headers |
| `rows` | string[][] | Row data |

---

### List

Bulleted or card-style list.

```json
{
  "type": "list",
  "id": "list-1",
  "props": {
    "title": "Recent News",
    "items": [
      {
        "title": "IBM Q4 Earnings Beat",
        "subtitle": "Reuters - Jan 15",
        "content": "IBM reported stronger than expected..."
      }
    ],
    "variant": "cards"
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `title` | string | List title |
| `items` | ListItem[] | List items |
| `variant` | "default" \| "cards" | Display style |

**ListItem:**
| Prop | Type | Description |
|------|------|-------------|
| `title` | string | Item title |
| `subtitle` | string | Optional subtitle |
| `content` | string | Item content |

---

### Input

Request user input via the GUI.

```json
{
  "type": "input",
  "id": "input-1",
  "props": {
    "inputType": "select",
    "label": "Select time period",
    "options": ["1 week", "1 month", "3 months", "1 year"],
    "placeholder": "Choose..."
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `inputType` | "text" \| "select" \| "multiselect" \| "date" \| "number" | Input type |
| `label` | string | Input label |
| `options` | string[] | Options for select types |
| `placeholder` | string | Placeholder text |

---

### Button

Action button.

```json
{
  "type": "button",
  "id": "button-1",
  "props": {
    "label": "Refresh Data",
    "variant": "primary"
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `label` | string | Button text |
| `variant` | "primary" \| "secondary" | Button style |

---

### Alert

Warning or information message.

```json
{
  "type": "alert",
  "id": "alert-1",
  "props": {
    "variant": "warning",
    "title": "Rate Limited",
    "message": "Too many requests. Please wait."
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `variant` | "info" \| "warning" \| "error" \| "success" | Alert type |
| `title` | string | Alert title |
| `message` | string | Alert message |

---

### Progress

Loading or progress indicator.

```json
{
  "type": "progress",
  "id": "progress-1",
  "props": {
    "message": "Loading stock data...",
    "indeterminate": true
  }
}
```

**Props:**
| Prop | Type | Description |
|------|------|-------------|
| `message` | string | Progress message |
| `value` | number | Progress value (0-100) |
| `indeterminate` | boolean | Show spinner vs bar |

---

## Layout Options

Components can be arranged in different layouts:

| Layout | Description |
|--------|-------------|
| `stack` | Vertical stack (default) |
| `grid` | Responsive grid (1-3 columns) |
| `split` | Two-column layout |

```json
{
  "type": "gui_update",
  "state": {
    "components": [...],
    "layout": "grid",
    "theme": "dark"
  }
}
```

## Themes

| Theme | Description |
|-------|-------------|
| `light` | Light background |
| `dark` | Dark background (default) |

## Adding Custom Components

1. Create component in `frontend/src/components/gui/`
2. Add type to `frontend/src/types.ts`
3. Register in `frontend/src/components/DynamicGUI.tsx`
4. Add generation logic in `backend/agents/gui_agent.py`
