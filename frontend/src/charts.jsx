import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { fmt } from './ui'

const compact = (v) => new Intl.NumberFormat('en-IN', { notation: 'compact' }).format(v)

function Chart({ title, data, xKey, as: Root = LineChart }) {
  const series = [['revenue', 'Revenue', '#2563eb'], ['spend', 'Spend', '#d97706']]
  return (
    <section className="card">
      <h2>{title}</h2>
      {data.length === 0 ? <p className="muted">No performance data yet.</p> : (
        <ResponsiveContainer width="100%" height={280}>
          <Root data={data}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey={xKey} tick={{ fontSize: 12 }} minTickGap={24} />
            <YAxis tickFormatter={compact} tick={{ fontSize: 12 }} width={48} />
            <Tooltip formatter={(v) => fmt.money(v)} />
            <Legend />
            {series.map(([key, name, color]) => Root === BarChart
              ? <Bar key={key} dataKey={key} name={name} fill={color} isAnimationActive={false} />
              : <Line key={key} dataKey={key} name={name} stroke={color} strokeWidth={2}
                  dot={data.length < 2} isAnimationActive={false} />)}
          </Root>
        </ResponsiveContainer>
      )}
    </section>
  )
}

export const Trend = ({ data }) => <Chart title="Daily revenue and spend" data={data} xKey="day" />
export const Channels = ({ data }) => <Chart title="By channel" data={data} xKey="channel" as={BarChart} />
