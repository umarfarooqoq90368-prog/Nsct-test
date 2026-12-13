import React from "react"
import { Input } from "react-bootstrap"
import { Button } from "react-bootstrap"
import { Form } from "react-bootstrap"

const LoginPage: React.FC = () => {
  return (
    <div>
      <h2>Login</h2>
      <Form>
        <Input.Group>
          <Input placeholder="Username" />
        </Input.Group>
        <Input.Group>
          <Input type="password" placeholder="Password" />
        </Input.Group>
        <Button type="primary">Login</Button>
      </Form>
    </div>
  )
}
export default LoginPage