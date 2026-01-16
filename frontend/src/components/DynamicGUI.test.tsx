import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { DynamicGUI } from './DynamicGUI'
import type { GUIState } from '../types'

describe('DynamicGUI', () => {
  const mockOnUserInput = vi.fn()

  beforeEach(() => {
    mockOnUserInput.mockClear()
  })

  it('renders welcome state when no components', () => {
    const state: GUIState = {
      components: [],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('Ready to assist')).toBeInTheDocument()
    expect(screen.getByText(/Start speaking/i)).toBeInTheDocument()
  })

  it('renders text component', () => {
    const state: GUIState = {
      components: [
        {
          type: 'text',
          id: 'text-1',
          props: { content: 'Hello World', variant: 'title' },
        },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('Hello World')).toBeInTheDocument()
  })

  it('renders card component', () => {
    const state: GUIState = {
      components: [
        {
          type: 'card',
          id: 'card-1',
          props: { title: 'IBM', value: '$187.42', trend: 'up' },
        },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('IBM')).toBeInTheDocument()
    expect(screen.getByText('$187.42')).toBeInTheDocument()
  })

  it('renders table component', () => {
    const state: GUIState = {
      components: [
        {
          type: 'table',
          id: 'table-1',
          props: {
            columns: ['Name', 'Price'],
            rows: [['IBM', '$100']],
          },
        },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('Name')).toBeInTheDocument()
    expect(screen.getByText('Price')).toBeInTheDocument()
    expect(screen.getByText('IBM')).toBeInTheDocument()
  })

  it('renders alert component', () => {
    const state: GUIState = {
      components: [
        {
          type: 'alert',
          id: 'alert-1',
          props: {
            variant: 'error',
            title: 'Error',
            message: 'Something went wrong',
          },
        },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('Error')).toBeInTheDocument()
    expect(screen.getByText('Something went wrong')).toBeInTheDocument()
  })

  it('renders progress component', () => {
    const state: GUIState = {
      components: [
        {
          type: 'progress',
          id: 'progress-1',
          props: { message: 'Loading data...', indeterminate: true },
        },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('Loading data...')).toBeInTheDocument()
  })

  it('renders multiple components', () => {
    const state: GUIState = {
      components: [
        { type: 'text', id: 't1', props: { content: 'Header' } },
        { type: 'card', id: 'c1', props: { title: 'Card 1' } },
        { type: 'card', id: 'c2', props: { title: 'Card 2' } },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('Header')).toBeInTheDocument()
    expect(screen.getByText('Card 1')).toBeInTheDocument()
    expect(screen.getByText('Card 2')).toBeInTheDocument()
  })

  it('applies stack layout class', () => {
    const state: GUIState = {
      components: [{ type: 'text', id: 't1', props: { content: 'Test' } }],
      layout: 'stack',
      theme: 'light',
    }

    const { container } = render(
      <DynamicGUI state={state} onUserInput={mockOnUserInput} />
    )

    expect(container.firstChild).toHaveClass('flex', 'flex-col')
  })

  it('applies grid layout class', () => {
    const state: GUIState = {
      components: [{ type: 'text', id: 't1', props: { content: 'Test' } }],
      layout: 'grid',
      theme: 'light',
    }

    const { container } = render(
      <DynamicGUI state={state} onUserInput={mockOnUserInput} />
    )

    expect(container.firstChild).toHaveClass('grid')
  })

  it('handles unknown component type gracefully', () => {
    const state: GUIState = {
      components: [
        { type: 'unknown' as any, id: 'u1', props: {} },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText(/Unknown component/i)).toBeInTheDocument()
  })

  it('renders list component', () => {
    const state: GUIState = {
      components: [
        {
          type: 'list',
          id: 'list-1',
          props: {
            title: 'News',
            items: [
              { title: 'Article 1', content: 'Summary 1' },
              { title: 'Article 2', content: 'Summary 2' },
            ],
          },
        },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('News')).toBeInTheDocument()
    expect(screen.getByText('Article 1')).toBeInTheDocument()
    expect(screen.getByText('Article 2')).toBeInTheDocument()
  })

  it('renders chart component', () => {
    const state: GUIState = {
      components: [
        {
          type: 'chart',
          id: 'chart-1',
          props: {
            chartType: 'line',
            title: 'Price History',
            data: {
              labels: ['Jan', 'Feb'],
              datasets: [{ label: 'Price', data: [100, 110] }],
            },
          },
        },
      ],
      layout: 'stack',
      theme: 'light',
    }

    render(<DynamicGUI state={state} onUserInput={mockOnUserInput} />)

    expect(screen.getByText('Price History')).toBeInTheDocument()
  })
})
