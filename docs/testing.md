# Testing Guide

Aware includes comprehensive test suites for both backend and frontend.

## Backend Tests

### Running Tests

```bash
cd backend

# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=. --cov-report=html

# Run specific test file
python -m pytest tests/test_memory.py -v

# Run specific test
python -m pytest tests/test_memory.py::TestMemoryService::test_retain_success -v
```

### Test Structure

```
backend/tests/
├── __init__.py
├── test_memory.py      # Memory service tests
└── test_tools.py       # Agent tools tests
```

### Test Categories

#### Memory Service Tests (`test_memory.py`)

- **UserTaskMemory Tests**
  - Bank ID format validation
  - Global bank ID format
  - Memory isolation between users
  - Memory isolation between tasks

- **MemoryService Tests**
  - Retain operations (success, failure, global)
  - Recall operations (success, with global, deduplication, empty)
  - Reflect operations
  - User fact storage
  - User context retrieval

#### Tools Tests (`test_tools.py`)

- **Stock Tools Tests**
  - Tool definitions and parameters
  - `get_stock_price` execution
  - `get_stock_history` execution
  - `compare_stocks` execution
  - `get_market_news` execution

- **GUI Tools Tests**
  - Tool definitions
  - Component type validation

- **Tool Consistency Tests**
  - Timestamp format validation
  - Date sorting
  - Change calculation accuracy

### Writing Backend Tests

```python
import pytest
from services.memory import MemoryService, UserTaskMemory

class TestMyFeature:
    @pytest.fixture
    def my_fixture(self):
        return SomeService()

    @pytest.mark.asyncio
    async def test_async_operation(self, my_fixture):
        result = await my_fixture.do_something()
        assert result is not None

    def test_sync_operation(self):
        assert 1 + 1 == 2
```

### Mocking External Services

Tests mock LiveKit to avoid external dependencies:

```python
import sys
from unittest.mock import MagicMock

sys.modules['livekit'] = MagicMock()
sys.modules['livekit.rtc'] = MagicMock()
sys.modules['livekit.api'] = MagicMock()
```

HTTP mocking with respx:

```python
import respx
from httpx import Response

@respx.mock
@pytest.mark.asyncio
async def test_api_call():
    respx.post("http://localhost:8888/retain").mock(
        return_value=Response(200, json={"status": "ok"})
    )
    # Test code here
```

---

## Frontend Tests

### Running Tests

```bash
cd frontend

# Run tests in watch mode
npm run test

# Run tests once
npm run test:run

# Run with coverage
npm run test:coverage
```

### Test Structure

```
frontend/src/
├── types.test.ts                    # Type definition tests
├── components/
│   ├── RoomConnector.test.tsx       # Connection form tests
│   ├── DynamicGUI.test.tsx          # GUI renderer tests
│   └── gui/
│       ├── GUICard.test.tsx         # Card component tests
│       └── GUITable.test.tsx        # Table component tests
└── test/
    └── setup.ts                     # Test setup and mocks
```

### Test Categories

#### Type Tests (`types.test.ts`)

Validates TypeScript interfaces:
- SessionInfo
- GUIComponent
- GUIState
- Component props (Card, Chart, Table, etc.)

#### Component Tests

- **RoomConnector**
  - Form rendering
  - Input validation
  - Loading states
  - Submit handling

- **DynamicGUI**
  - Component rendering by type
  - Layout modes
  - Unknown component handling

- **GUICard**
  - Variant rendering
  - Trend styling

- **GUITable**
  - Column/row rendering

### Writing Frontend Tests

```typescript
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { MyComponent } from './MyComponent'

describe('MyComponent', () => {
  it('renders correctly', () => {
    render(<MyComponent title="Test" />)
    expect(screen.getByText('Test')).toBeInTheDocument()
  })

  it('handles click', () => {
    const handleClick = vi.fn()
    render(<MyComponent onClick={handleClick} />)

    fireEvent.click(screen.getByRole('button'))
    expect(handleClick).toHaveBeenCalled()
  })
})
```

### Test Setup

The test setup (`src/test/setup.ts`) mocks:
- LiveKit components and hooks
- Recharts (to avoid rendering issues)
- Browser APIs (ResizeObserver, matchMedia)

---

## Coverage Goals

| Component | Target |
|-----------|--------|
| Memory Service | 90%+ |
| Tools | 85%+ |
| GUI Components | 80%+ |
| API Endpoints | 75%+ |

## Continuous Integration

Tests run on every push:

```yaml
# Example GitHub Actions
- name: Run Backend Tests
  run: |
    cd backend
    pip install -r requirements.txt
    python -m pytest tests/ -v

- name: Run Frontend Tests
  run: |
    cd frontend
    npm install
    npm run test:run
```

## Test Best Practices

1. **Isolate tests** - Each test should be independent
2. **Mock external services** - Don't rely on network
3. **Test edge cases** - Empty inputs, errors, boundaries
4. **Use descriptive names** - `test_recall_returns_empty_for_unknown_query`
5. **Keep tests fast** - Mock slow operations
6. **Test behavior, not implementation** - Focus on outputs
