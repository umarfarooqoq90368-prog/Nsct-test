import React from "react"
import { Input } from "react-bootstrap"
import { Button } from "react-bootstrap"

const RegisterPage: React.FC = () => {
  return (
    <div>
      <h2>Register</h2>
      <Input.Group>
        <Input placeholder="Username" />
        <Input type="password" placeholder="Password" />
        <Button type="primary">Create Account</Button>
      </Input.Group>
    </div>
  )
}
export default RegisterPage