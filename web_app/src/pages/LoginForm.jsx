import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Login } from "../api/authApi.js"
import { ROLES } from "../constants/constants.js"


const LoginForm = () => {
    const navigate = useNavigate();
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState(null);

    const submitForm = async (e) => {
        e.preventDefault();

        try {
            // ------------------ Logging in --------------------
            const data = await Login({email, password});

            if (data.token && data.error === '') {
                localStorage.setItem("token", data.token);
                localStorage.setItem("role", data.role);
                localStorage.setItem("id", data.id);

                window.dispatchEvent(new Event("authChanged"));

                // Redirecting to the right page, based on role from payload
                if (localStorage.getItem("role") === ROLES.ADMIN) {
                navigate('/admin');
                }
                else if (localStorage.getItem("role") === ROLES.OWNER_EVENT) {
                navigate('/owner-event');
                }
                else if (localStorage.getItem("role") === ROLES.CLIENT) {
                    navigate('/client');
                }
            }
            else if (data.error) {
                setError(data.error);
            }
        }
        catch (err) {
            setError(err.message);
        }
    }

    return (
        <>
            <form className="login-form" onSubmit={submitForm}>
                <input
                    id="login-email"
                    required
                    type="text"
                    placeholder="Email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                />
                <input
                    id="login-password"
                    required
                    type="password"
                    placeholder="Password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                />
                <button
                    className="login-btn"
                    type="submit">
                        Login
                </button>
            </form>

            {error &&
                <h2 style={{color: "red", textAlign: "center"}}>Error: {error}</h2>
            }
        </>

    )
}


export default LoginForm