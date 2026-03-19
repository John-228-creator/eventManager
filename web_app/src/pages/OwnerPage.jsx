import { useState } from "react";
import Events from "../components/Events.jsx";
import EventPackets from "../components/EventPackets.jsx";
import AddEventForm from "../components/AddEventForm.jsx";
import AddEventPacketForm from "../components/AddEventPacketForm.jsx";


const OwnerPage = () => {
    const [isVisibleEventForm, setIsVisibleEventForm] = useState(false);
    const [selectedEvents, setSelectedEvents] = useState([]);
    const [isVisibleEventPacketForm, setIsVisibleEventPacketForm] = useState(false);

    const toggleEvent = (id) => {
        setSelectedEvents(prev => {
            if (prev.includes(id)) {
                return prev.filter(e => e !== id);
            }
            return [...prev, id];
        });
    };

    return (
        <>
            {/* -------------- Events section + addEvent button + form ---------------- */}
            <Events
                isVisibleEventPacketForm={isVisibleEventPacketForm}
                selectedEvents={selectedEvents}
                onToggleEvent={toggleEvent}
            />

            <button
                className="add-event-button"
                onClick={ () => { setIsVisibleEventForm(true) } }
            >
                Add Event
            </button>

            {isVisibleEventForm &&
                <AddEventForm onSuccess={ () => setIsVisibleEventForm(false) } />
            }

            <hr />

            {/* --------- Event packets section + addEventPacket button + form --------- */}
            <EventPackets />

            <button
                className="add-event-button"
                onClick={ () => { setIsVisibleEventPacketForm(true) } }
            >
                Add event packet
            </button>

            {isVisibleEventPacketForm &&
                <AddEventPacketForm
                    onSuccess={ () => {
                        setIsVisibleEventPacketForm(false)
                        setSelectedEvents([]);
                    }}
                    selectedEvents={selectedEvents}
                />
            }

        </>
    )
}

export default OwnerPage