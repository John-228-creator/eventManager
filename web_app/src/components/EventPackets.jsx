import { useEffect, useState } from "react";
import { deleteEventPacketById, getAllEventPackets } from "../api/eventApi.js";
import EventPacketCard from "./EventPacketCard.jsx";
import { ROLES } from "../constants/constants.js";


const EventPackets = () => {
    const [eventPackets, setEventPackets] = useState([]);

    const isOwner = localStorage.getItem("role") === ROLES.OWNER_EVENT;

    useEffect(() => {
        const fetchEventPackets = async () => {
            const res = await getAllEventPackets();
            setEventPackets(res.data);
        }
        fetchEventPackets();
    }, [])

    const onDeleteEventPacket = async(id) => {
        try {
            await deleteEventPacketById(id);
            setEventPackets(prev =>
                prev.filter( eventPacket => eventPacket.ID !== id )
            )
        }
        catch (err) {
            console.error(err);
        }
    }

    return (
        <>
            <h1 style={{textAlign: "center"}}>Event Packets</h1>

            <div className="events-container">
                {eventPackets.map((eventPacket) => (
                    <EventPacketCard
                        key={eventPacket.ID}
                        eventPacket={eventPacket}
                        isOwner={isOwner}
                        onDelete={onDeleteEventPacket}
                    />
                ))}
            </div>
        </>
    )
}

export default EventPackets;