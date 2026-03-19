import { useNavigate } from "react-router-dom";


const ClientCard = ({clientData, onDelete}) => {
    console.log(clientData)
    const navigate = useNavigate();

    return (
        <div className="user-card">
            <div className="user-card-left">

                {/*email is required, cant be absent*/}
                <h3>Email: {clientData.email}</h3>

                {clientData.nume &&
                    <h3>Nume: {clientData.nume}</h3>
                }

                {clientData.prenume &&
                    <h3>Prenume: {clientData.prenume}</h3>
                }

                {clientData.social_media && Object.keys(clientData.social_media).length > 0 &&
                    <>
                        <h3>Link-uri social media:</h3>
                        <ul style={{color: "white"}}>
                            {Object.entries(clientData.social_media).map(([platform, value], index) => (
                            <li key={index}>
                                {platform}: {value}
                            </li>
                            ))}
                        </ul>
                    </>
                }
            </div>

            <div className="user-card-right">
                <button
                    className="update-user-button"
                    onClick={ () => navigate("/client-update") }>
                    Update
                </button>

                <button
                    className="delete-user-button"
                    onClick={ async () => {
                        if (!window.confirm("Are you sure you want to delete this client?")) return;
                        const data = await onDelete(clientData.email);
                        console.log('data', data);
                    } }>

                    Delete
                </button>
            </div>
        </div>
    )
}

export default ClientCard;