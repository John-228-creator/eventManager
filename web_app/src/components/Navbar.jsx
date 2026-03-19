import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Invalidate } from "../api/authApi.js";
import "../styles/Navbar.css";

const Navbar = () => {
    const navigate = useNavigate();
    const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("token"));

    useEffect(() => {
        const updateAuth = () => {
            setLoggedIn(!!localStorage.getItem("token"));
        };

        window.addEventListener("authChanged", updateAuth);

        return () => {
            window.removeEventListener("authChanged", updateAuth);
        };
    }, []);

    const handleLogout = async () => {
        const token = localStorage.getItem("token");

        if (token) {
            await Invalidate({ token });
        }

        localStorage.clear();
        window.dispatchEvent(new Event("authChanged"));
        navigate("/");
    };

    return (
        <header className="navbar">
            <div className="navbar-top">
                <h1 className="navbar-title">Event Manager</h1>

                <div className="navbar-actions">
                    {loggedIn
                        ?
                        <button onClick={handleLogout}>
                            Logout
                        </button>
                        :
                        <>
                            <button onClick={ () => navigate("/login") }>
                                Login
                            </button>
                            <button onClick={ () => navigate("/register") }>
                                Register
                            </button>
                        </>
                    }
                </div>
            </div>
        </header>
    );
};

export default Navbar;