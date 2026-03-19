import { useState, useEffect } from "react";
import { getAllClients } from "../api/clientApi";
import ClientCard from "./ClientCard";
import { deleteClientByEmail } from "../api/clientApi.js";

const Clients = () => {
    const [clients, setClients] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchAllClients = async () => {
            const response = await getAllClients();
            setClients(response);
            setLoading(false);
        }
        fetchAllClients();
    }, []);

    const handleDeleteClient = async (email) => {
        const res = await deleteClientByEmail(email);
        setClients(prev => prev.filter(clients => clients.email !== email));
        return res;
    }

    return (
        <>
            <h1 className={"user-text"}>Clients Section</h1>
            {loading ?
                <h4>Loading...</h4>
                :
                <>
                    {clients.map( (client) => (
                    <ClientCard
                        key={client.email}
                        clientData={client}
                        onDelete={handleDeleteClient}
                    />
                    ))
                }
                </>
            }
        </>
    )
}

export default Clients;