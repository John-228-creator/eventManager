import { useState, useEffect } from "react";
import { getOwnerEventPackets, getOwnerEvents } from "../api/eventApi.js";
import { useNavigate } from "react-router-dom";


const OwnerCard = ({ownerData, onDelete}) => {
    const [events, setEvents] = useState({
        data: [],
        links: []
    });
    const [eventPackets, setEventPackets] = useState({
        data: [],
        links: []
    });

    const navigate = useNavigate();

    const [loadingEvents, setLoadingEvents] = useState(true);
    const [loadingEventPackets, setLoadingEventPackets] = useState(true);


    useEffect(() => {
        const fetchEvents = async () => {
            const events = await getOwnerEvents(ownerData.id);
            setEvents(events);
            setLoadingEvents(false);
        }
        fetchEvents();
    }, [ownerData.id]);

    useEffect(() => {
        const fetchEventPackets = async () => {
            const eventPackets = await getOwnerEventPackets(ownerData.id);
            setEventPackets(eventPackets);
            setLoadingEventPackets(false);
        }
        fetchEventPackets();
    }, [ownerData.id]);

    return (
        <>
            <div className="user-card">
                <div className="user-card-left">
                    <p style={{color: "white"}}><b style={{fontSize: "18px"}}>Email: </b>{ownerData.email}</p>
                    { !loadingEvents && events.data ?
                        <>
                            {events.data.length > 0 && <h3>Evenimente: </h3>}
                            <ul style={{color: "white"}}>
                                {events.data.map((event) => (
                                    <li key={event.ID}>{event.Nume}</li>

                                ))}
                            </ul>
                        </>
                        :
                        <h3>Loading Events...</h3>
                    }

                    { !loadingEventPackets && eventPackets.data ?
                        <>
                            {eventPackets.data.length > 0 && <h3>Pachete de evenimente: </h3>}
                            <ul style={{color: "white"}}>
                                {eventPackets.data.map((eventPacket) => (
                                    <li key={eventPacket.ID}>{eventPacket.Nume}</li>
                                ))}
                            </ul>
                        </>
                        :
                        <h3>Loading event packets...</h3>
                    }
                </div>

                <div className="user-card-right">
                    <button
                        className="update-user-button"
                        onClick={ () => navigate('/owner-update') }>

                        Update
                    </button>

                    <button
                        className="delete-user-button"
                        onClick={ () => {
                            if (!window.confirm("Are you sure you want to delete this owner ?")) return;
                            onDelete(ownerData.email)
                        } }>

                        Delete
                    </button>
                </div>
            </div>
        </>
    )
}

export default OwnerCard;