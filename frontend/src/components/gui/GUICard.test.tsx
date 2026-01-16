import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { GUICard } from './GUICard'

describe('GUICard', () => {
  it('renders with title', () => {
    render(<GUICard title="Test Card" />)

    expect(screen.getByText('Test Card')).toBeInTheDocument()
  })

  it('renders with subtitle', () => {
    render(<GUICard title="Card" subtitle="Subtitle text" />)

    expect(screen.getByText('Subtitle text')).toBeInTheDocument()
  })

  it('renders with value', () => {
    render(<GUICard title="Price" value="$187.42" />)

    expect(screen.getByText('$187.42')).toBeInTheDocument()
  })

  it('renders with change in metric variant', () => {
    render(<GUICard title="Stock" variant="metric" value="$100" change="+2.34 (1.26%)" />)

    expect(screen.getByText('+2.34 (1.26%)')).toBeInTheDocument()
  })

  it('renders with content', () => {
    render(<GUICard title="Info" content="Additional information here" />)

    expect(screen.getByText('Additional information here')).toBeInTheDocument()
  })

  it('applies up trend styling in metric variant', () => {
    render(<GUICard title="Stock" variant="metric" value="$100" trend="up" change="+5%" />)

    const changeElement = screen.getByText('+5%')
    expect(changeElement).toHaveClass('text-emerald-400')
  })

  it('applies down trend styling in metric variant', () => {
    render(<GUICard title="Stock" variant="metric" value="$100" trend="down" change="-3%" />)

    const changeElement = screen.getByText('-3%')
    expect(changeElement).toHaveClass('text-red-400')
  })

  it('applies neutral trend styling in metric variant', () => {
    render(<GUICard title="Stock" variant="metric" value="$100" trend="neutral" change="0%" />)

    const changeElement = screen.getByText('0%')
    expect(changeElement).toHaveClass('text-slate-400')
  })

  it('renders metric variant', () => {
    render(<GUICard title="IBM" variant="metric" value="$100" />)

    expect(screen.getByText('IBM')).toBeInTheDocument()
    expect(screen.getByText('$100')).toBeInTheDocument()
  })

  it('renders hero variant with full content', () => {
    render(
      <GUICard
        title="Aware"
        subtitle="Voice-First AI"
        content="Welcome message"
        variant="hero"
      />
    )

    expect(screen.getByText('Aware')).toBeInTheDocument()
    expect(screen.getByText('Voice-First AI')).toBeInTheDocument()
    expect(screen.getByText('Welcome message')).toBeInTheDocument()
  })
})
