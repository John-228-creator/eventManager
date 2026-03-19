import { useState } from "react";
import { registerClient } from "../api/authApi.js";


const AddClientPage = () => {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [nume, setNume] = useState("");
    const [prenume, setPrenume] = useState("");
    const [socialMedia, setSocialMedia] = useState([
        { key: "", value: "" }
    ]);

    const [success, setSuccess] = useState(null);
    const [message, setMessage] = useState("");

    const handleSubmit = async (e) => {
        e.preventDefault();

        const socialMediaDict = {}
        socialMedia.forEach(({key, value}) => {
            if (key && value) socialMediaDict[key] = value;
        })

        console.log(socialMediaDict);

        const data = await registerClient(
            {email, password, nume, prenume, social_media: socialMediaDict}
        );
        setMessage(data.message);
        setSuccess(data.success);
    }

    const handleSocialMediaChange = (index, field, value) => {
        const updated = [...socialMedia];
        updated[index][field] = value;
        setSocialMedia(updated);
    }

    const addLink = () => {
        setSocialMedia([...socialMedia, { key: "", value: "" }]);
    }

    return (
        <>
            <h1 className="form-page-title">Register Client</h1>

            <form
                className="add-user-form"
                onSubmit={ handleSubmit }
                id="register-client-form"
            >
                <input
                    required={true}
                    name="email"
                    placeholder="Email"
                    type="email"
                    value={email}
                    id="register-client-email"
                    onChange={(e) => setEmail(e.target.value)}
                />
                <input
                    required={true}
                    name="password"
                    placeholder="Password"
                    type="password"
                    value={password}
                    id="register-client-password"
                    onChange={(e) => setPassword(e.target.value)}

                />
                <input
                    required={true}
                    name="nume"
                    placeholder="Nume"
                    type="nume"
                    value={nume}
                    id="register-client-nume"
                    onChange={(e) => setNume(e.target.value)}
                />
                <input
                    required={true}
                    name="prenume"
                    placeholder="Prenume"
                    type="prenume"
                    value={prenume}
                    id="register-client-prenume"
                    onChange={(e) => setPrenume(e.target.value)}
                />

                {/* --------------- Social media section of the form -------------- */}
                <div className="social-media-block">
                    <h3>Social Media: </h3>
                    {socialMedia.map((social, index) => (
                        <div key={index} className="social-media-inputs">
                            <input
                                name={`social-media-key-${index}`}
                                placeholder="Social Media Platform (Instagram)"
                                value={social.key}
                                onChange={(e) => (
                                    handleSocialMediaChange(index, "key", e.target.value)
                                )}
                            />
                            <input
                                name={`social-media-value-${index}`}
                                placeholder="Social Media Link (Instagram username)"
                                value={social.value}
                                onChange={(e) => (
                                    handleSocialMediaChange(index, "value", e.target.value)
                                )}
                            />
                        </div>
                    ))}
                    <button
                        type="button"
                        onClick={ addLink }
                    >
                        Add Link
                    </button>

                </div>
            </form>
            {/* -------------------------- Form button ------------------------- */}
            <button
                type="submit"
                className="add-user-form-button"
                form="register-client-form"
            >
                Submit
            </button>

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

export default AddClientPage