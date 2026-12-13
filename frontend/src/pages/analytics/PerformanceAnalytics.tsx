import React, { useEffect, useState } from "react"
import { Row } from "react-bootstrap"
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts"

interface TopicPerformance {
  topic: string
  subject: string
  accuracy: number
  correct_count: number
  attempted_count: number
  cognitive_level?: string
  difficulty?: string
}

const PerformanceAnalytics: React.FC = () => {
  const [data, setData] = useState<TopicPerformance[]>([
    { topic: "Mathematics", subject: "NSCT", accuracy: 85, correct_count: 17, attempted_count: 20 },
    { topic: "Physics", subject: "NSCT", accuracy: 78, correct_count: 15, attempted_count: 20 },
    { topic: "Chemistry", subject: "NSCT", accuracy: 92, correct_count: 18, attempted_count: 20 },
  ])

  return (
    <div>
      <h2>Performance Analytics</h2>
      <ResponsiveContainer width="100%" height={400}>
        <BarChart data={data}>
          <XAxis dataKey="topic" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="accuracy" name="Accuracy" fill="#8884d8" />
          <Bar dataKey="correct_count" name="Correct" fill="#82ca9d" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export default PerformanceAnalytics