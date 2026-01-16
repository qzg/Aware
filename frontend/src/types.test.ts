import { describe, it, expect } from 'vitest'
import type {
  SessionInfo,
  GUIComponent,
  GUIState,
  CardProps,
  ChartProps,
  TableProps,
  ListProps,
  InputProps,
  AlertProps,
  ProgressProps,
  TextProps,
} from './types'

describe('Type definitions', () => {
  describe('SessionInfo', () => {
    it('should accept valid session info', () => {
      const session: SessionInfo = {
        roomName: 'aware-user123-abc',
        taskId: 'abc',
        token: 'eyJhbGciOiJIUzI1NiJ9...',
        livekitUrl: 'wss://example.livekit.cloud',
        userId: 'user123',
      }

      expect(session.roomName).toBe('aware-user123-abc')
      expect(session.taskId).toBe('abc')
      expect(session.userId).toBe('user123')
    })
  })

  describe('GUIComponent', () => {
    it('should accept valid GUI component', () => {
      const component: GUIComponent = {
        type: 'card',
        id: 'card-1',
        props: {
          title: 'Test Card',
          value: '100',
        },
      }

      expect(component.type).toBe('card')
      expect(component.id).toBe('card-1')
    })

    it('should accept all component types', () => {
      const types: GUIComponent['type'][] = [
        'text',
        'card',
        'chart',
        'table',
        'input',
        'button',
        'select',
        'progress',
        'alert',
        'list',
      ]

      types.forEach((type) => {
        const component: GUIComponent = {
          type,
          id: `${type}-1`,
          props: {},
        }
        expect(component.type).toBe(type)
      })
    })
  })

  describe('GUIState', () => {
    it('should accept valid GUI state', () => {
      const state: GUIState = {
        components: [
          { type: 'text', id: 't1', props: { content: 'Hello' } },
          { type: 'card', id: 'c1', props: { title: 'Card' } },
        ],
        layout: 'stack',
        theme: 'light',
      }

      expect(state.components.length).toBe(2)
      expect(state.layout).toBe('stack')
    })

    it('should accept different layouts', () => {
      const layouts: GUIState['layout'][] = ['stack', 'grid', 'split']

      layouts.forEach((layout) => {
        const state: GUIState = {
          components: [],
          layout,
          theme: 'light',
        }
        expect(state.layout).toBe(layout)
      })
    })
  })

  describe('CardProps', () => {
    it('should accept full card props', () => {
      const props: CardProps = {
        title: 'IBM',
        subtitle: 'International Business Machines',
        value: '$187.42',
        change: '+2.34 (1.26%)',
        content: 'Additional content',
        trend: 'up',
        variant: 'metric',
      }

      expect(props.title).toBe('IBM')
      expect(props.trend).toBe('up')
    })

    it('should accept minimal card props', () => {
      const props: CardProps = {
        title: 'Simple Card',
      }

      expect(props.title).toBe('Simple Card')
      expect(props.subtitle).toBeUndefined()
    })
  })

  describe('ChartProps', () => {
    it('should accept line chart props', () => {
      const props: ChartProps = {
        chartType: 'line',
        title: 'Stock Price',
        data: {
          labels: ['Jan', 'Feb', 'Mar'],
          datasets: [
            {
              label: 'Price',
              data: [100, 110, 105],
              borderColor: '#3b82f6',
            },
          ],
        },
      }

      expect(props.chartType).toBe('line')
      expect(props.data.labels.length).toBe(3)
    })

    it('should accept all chart types', () => {
      const chartTypes: ChartProps['chartType'][] = [
        'line',
        'bar',
        'pie',
        'candlestick',
        'area',
      ]

      chartTypes.forEach((chartType) => {
        const props: ChartProps = {
          chartType,
          title: 'Test Chart',
          data: { labels: [], datasets: [] },
        }
        expect(props.chartType).toBe(chartType)
      })
    })
  })

  describe('TableProps', () => {
    it('should accept valid table props', () => {
      const props: TableProps = {
        title: 'Stock Comparison',
        columns: ['Ticker', 'Price', 'Change'],
        rows: [
          ['IBM', '$187.42', '+1.26%'],
          ['AAPL', '$243.85', '-0.49%'],
        ],
      }

      expect(props.columns.length).toBe(3)
      expect(props.rows.length).toBe(2)
    })
  })

  describe('ListProps', () => {
    it('should accept list with items', () => {
      const props: ListProps = {
        title: 'News',
        items: [
          {
            title: 'Article 1',
            subtitle: 'Reuters',
            content: 'Summary...',
          },
          {
            title: 'Article 2',
          },
        ],
        variant: 'cards',
      }

      expect(props.items.length).toBe(2)
      expect(props.variant).toBe('cards')
    })
  })

  describe('InputProps', () => {
    it('should accept select input', () => {
      const props: InputProps = {
        inputType: 'select',
        label: 'Choose period',
        options: ['1 week', '1 month', '3 months'],
        placeholder: 'Select...',
      }

      expect(props.inputType).toBe('select')
      expect(props.options?.length).toBe(3)
    })

    it('should accept all input types', () => {
      const inputTypes: InputProps['inputType'][] = [
        'text',
        'select',
        'multiselect',
        'date',
        'number',
      ]

      inputTypes.forEach((inputType) => {
        const props: InputProps = {
          inputType,
          label: 'Test Input',
        }
        expect(props.inputType).toBe(inputType)
      })
    })
  })

  describe('AlertProps', () => {
    it('should accept error alert', () => {
      const props: AlertProps = {
        variant: 'error',
        title: 'Error',
        message: 'Something went wrong',
      }

      expect(props.variant).toBe('error')
    })

    it('should accept all alert variants', () => {
      const variants: AlertProps['variant'][] = [
        'info',
        'warning',
        'error',
        'success',
      ]

      variants.forEach((variant) => {
        const props: AlertProps = {
          variant,
          title: 'Alert',
          message: 'Message',
        }
        expect(props.variant).toBe(variant)
      })
    })
  })

  describe('ProgressProps', () => {
    it('should accept indeterminate progress', () => {
      const props: ProgressProps = {
        message: 'Loading...',
        indeterminate: true,
      }

      expect(props.indeterminate).toBe(true)
    })

    it('should accept determinate progress', () => {
      const props: ProgressProps = {
        message: 'Uploading...',
        value: 75,
        indeterminate: false,
      }

      expect(props.value).toBe(75)
    })
  })

  describe('TextProps', () => {
    it('should accept text with variant', () => {
      const props: TextProps = {
        content: 'Welcome to Aware',
        variant: 'title',
      }

      expect(props.content).toBe('Welcome to Aware')
      expect(props.variant).toBe('title')
    })
  })
})
