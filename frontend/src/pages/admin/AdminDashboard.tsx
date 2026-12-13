import React from "react"
import { Row, Col, Card, Badge, Button } from "react-bootstrap"

const AdminDashboard: React.FC = () => {
  return (
    <div>
      <Row>
        <Col md={4}>
          <Card>
            <Card.Header>Users</Card.Header>
            <Card.Body>
              <Badge pill>0</Badge>
            </Card.Body>
          </Card>
        </Col>
        <Col md={4}>
          <Card>
            <Card.Header>Examinations</Card.Header>
            <Card.Body>
              <Badge pill>0</Badge>
            </Card.Body>
          </Card>
        </Col>
        <Col md={4}>
          <Card>
            <Card.Header>Analytics</Card.Header>
            <Card.Body>
              <Badge pill>0</Badge>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default AdminDashboard
