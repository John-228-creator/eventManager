import { useState, useEffect } from "react";
import {deleteEventById, getAllEvents} from "../api/eventApi.js";
import EventCard from "./EventCard.jsx";
import { ROLES } from "../constants/constants.js";


const Events = ({ isVisibleEventPacketForm, selectedEvents, onToggleEvent }) => {
    const [events, setEvents] = useState([]);

    const isOwner = localStorage.getItem('role') === ROLES.OWNER_EVENT ;

    useEffect(() => {
        const fetchEvents = async () => {
            const res = await getAllEvents();
            setEvents(res.data);
        }
        fetchEvents();
    }, [])

    const onDeleteEvent = async(id) => {
        try {
            await deleteEventById(id);
            setEvents(prev => {
                const updated = prev.filter(event => event.ID !== id);
                console.log("prev:", prev);
                console.log("updated:", updated);
                return updated;
            });
        }
        catch (e) {
            console.error(e);
        }
    }

    return (
        <>
            <h1 style={{textAlign: "center"}}>Events</h1>

            <div className="events-container">
                {events.map((event) => (
                    <EventCard
                        key={event.ID}
                        event={event}
                        isOwner={isOwner}
                        onDelete={onDeleteEvent}

                        isClickable={isVisibleEventPacketForm}
                        isSelected={ selectedEvents?.includes(event.id) }
                        onToggle={onToggleEvent}
                    />
                ))}
            </div>
        </>
    )
}

export default Events;