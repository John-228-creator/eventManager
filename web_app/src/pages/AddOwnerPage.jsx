import { useState } from "react";
import { registerOwner } from "../api/authApi.js";


const AddOwnerPage = () => {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [success, setSuccess] = useState(null);
    const [message, setMessage] = useState("");

    const handleSubmit = async (e) => {
        e.preventDefault();

        const data = await registerOwner({email, password});
        setMessage(data.message);
        setSuccess(data.success);
    }

    return (
        <>
            <h1 className="form-page-title">Register Owner</h1>

            <form className="add-user-form" onSubmit={handleSubmit}>
                <input
                    placeholder="Email"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    />
                <input
                    placeholder="Password"
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}

                />

                <button type="submit">
                    Submit
                </button>

            </form>

            {success !== null &&
                <h2 className={
                    success ? "success-msg" : "error-msg"
                }>
                    {success ? `Success: ${message}` : `Error: ${message}`}
                </h2>
            }
        </>
    )
}

export default AddOwnerPage