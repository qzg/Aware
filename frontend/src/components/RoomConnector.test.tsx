import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { RoomConnector } from './RoomConnector'

describe('RoomConnector', () => {
  const mockOnConnect = vi.fn()

  beforeEach(() => {
    mockOnConnect.mockClear()
  })

  it('renders the title and description', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    expect(screen.getByText('Aware')).toBeInTheDocument()
    expect(screen.getByText('Voice-First AI Interface')).toBeInTheDocument()
  })

  it('renders input fields', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    expect(screen.getByLabelText(/Your Name or ID/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/What would you like to do/i)).toBeInTheDocument()
  })

  it('renders start session button', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    expect(screen.getByRole('button', { name: /Start Session/i })).toBeInTheDocument()
  })

  it('disables button when user ID is empty', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    const button = screen.getByRole('button', { name: /Start Session/i })
    expect(button).toBeDisabled()
  })

  it('enables button when user ID is entered', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    const input = screen.getByLabelText(/Your Name or ID/i)
    fireEvent.change(input, { target: { value: 'testuser' } })

    const button = screen.getByRole('button', { name: /Start Session/i })
    expect(button).not.toBeDisabled()
  })

  it('calls onConnect with user ID when form is submitted', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    const userInput = screen.getByLabelText(/Your Name or ID/i)
    fireEvent.change(userInput, { target: { value: 'alice' } })

    const button = screen.getByRole('button', { name: /Start Session/i })
    fireEvent.click(button)

    expect(mockOnConnect).toHaveBeenCalledWith('alice', undefined)
  })

  it('calls onConnect with task description when provided', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    const userInput = screen.getByLabelText(/Your Name or ID/i)
    fireEvent.change(userInput, { target: { value: 'bob' } })

    const taskInput = screen.getByLabelText(/What would you like to do/i)
    fireEvent.change(taskInput, { target: { value: 'Analyze stocks' } })

    const button = screen.getByRole('button', { name: /Start Session/i })
    fireEvent.click(button)

    expect(mockOnConnect).toHaveBeenCalledWith('bob', 'Analyze stocks')
  })

  it('trims whitespace from inputs', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    const userInput = screen.getByLabelText(/Your Name or ID/i)
    fireEvent.change(userInput, { target: { value: '  charlie  ' } })

    const taskInput = screen.getByLabelText(/What would you like to do/i)
    fireEvent.change(taskInput, { target: { value: '  Test task  ' } })

    const button = screen.getByRole('button', { name: /Start Session/i })
    fireEvent.click(button)

    expect(mockOnConnect).toHaveBeenCalledWith('charlie', 'Test task')
  })

  it('shows loading state when connecting', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={true} />)

    expect(screen.getByText(/Connecting/i)).toBeInTheDocument()
    expect(screen.getByRole('button')).toBeDisabled()
  })

  it('disables inputs when connecting', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={true} />)

    expect(screen.getByLabelText(/Your Name or ID/i)).toBeDisabled()
    expect(screen.getByLabelText(/What would you like to do/i)).toBeDisabled()
  })

  it('does not submit with only whitespace user ID', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    const userInput = screen.getByLabelText(/Your Name or ID/i)
    fireEvent.change(userInput, { target: { value: '   ' } })

    const button = screen.getByRole('button', { name: /Start Session/i })
    expect(button).toBeDisabled()
  })

  it('handles empty task description as undefined', () => {
    render(<RoomConnector onConnect={mockOnConnect} isConnecting={false} />)

    const userInput = screen.getByLabelText(/Your Name or ID/i)
    fireEvent.change(userInput, { target: { value: 'dave' } })

    // Leave task description empty
    const button = screen.getByRole('button', { name: /Start Session/i })
    fireEvent.click(button)

    expect(mockOnConnect).toHaveBeenCalledWith('dave', undefined)
  })
})
