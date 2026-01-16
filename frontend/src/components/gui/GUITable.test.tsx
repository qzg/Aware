import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { GUITable } from './GUITable'

describe('GUITable', () => {
  const sampleTable = {
    columns: ['Ticker', 'Price', 'Change'],
    rows: [
      ['IBM', '$187.42', '+1.26%'],
      ['AAPL', '$243.85', '-0.49%'],
      ['GOOGL', '$192.18', '+1.83%'],
    ],
  }

  it('renders table with title', () => {
    render(<GUITable title="Stock Comparison" {...sampleTable} />)

    expect(screen.getByText('Stock Comparison')).toBeInTheDocument()
  })

  it('renders column headers', () => {
    render(<GUITable {...sampleTable} />)

    expect(screen.getByText('Ticker')).toBeInTheDocument()
    expect(screen.getByText('Price')).toBeInTheDocument()
    expect(screen.getByText('Change')).toBeInTheDocument()
  })

  it('renders all rows', () => {
    render(<GUITable {...sampleTable} />)

    expect(screen.getByText('IBM')).toBeInTheDocument()
    expect(screen.getByText('AAPL')).toBeInTheDocument()
    expect(screen.getByText('GOOGL')).toBeInTheDocument()
  })

  it('renders all cell values', () => {
    render(<GUITable {...sampleTable} />)

    expect(screen.getByText('$187.42')).toBeInTheDocument()
    expect(screen.getByText('+1.26%')).toBeInTheDocument()
    expect(screen.getByText('$243.85')).toBeInTheDocument()
    expect(screen.getByText('-0.49%')).toBeInTheDocument()
  })

  it('renders empty table gracefully', () => {
    render(<GUITable columns={['A', 'B']} rows={[]} />)

    expect(screen.getByText('A')).toBeInTheDocument()
    expect(screen.getByText('B')).toBeInTheDocument()
  })

  it('handles single row', () => {
    render(
      <GUITable
        columns={['Name', 'Value']}
        rows={[['Single', 'Row']]}
      />
    )

    expect(screen.getByText('Single')).toBeInTheDocument()
    expect(screen.getByText('Row')).toBeInTheDocument()
  })

  it('handles single column', () => {
    render(
      <GUITable
        columns={['Items']}
        rows={[['Item 1'], ['Item 2'], ['Item 3']]}
      />
    )

    expect(screen.getByText('Items')).toBeInTheDocument()
    expect(screen.getByText('Item 1')).toBeInTheDocument()
    expect(screen.getByText('Item 2')).toBeInTheDocument()
    expect(screen.getByText('Item 3')).toBeInTheDocument()
  })
})
