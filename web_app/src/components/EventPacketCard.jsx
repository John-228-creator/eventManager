import { useNavigate } from "react-router-dom";


const EventPacketCard = ({eventPacket, isOwner, onDelete}) => {
    console.log("EventPacket: ", eventPacket);
    const isEventPacketOwner = eventPacket.ID_OWNER.toString() === localStorage.getItem('id')
    const navigate = useNavigate();
    return (
        <div className="event-card">
            <h3 className="event-name">{eventPacket.Nume}</h3>
            <hr/>
            { isOwner && (
                <h3>
                    { isEventPacketOwner
                        ? "Your event packet"
                        : `Owner id: ${eventPacket.ID_OWNER}`
                    }
                </h3>
            )}
            { eventPacket.Locatie     && <h3>Locatie: {eventPacket.Locatie}</h3>          }
            { eventPacket.Descriere   && <h3>{eventPacket.Descriere}</h3>                 }
            { eventPacket.NumarLocuri && <h3>Numar Locuri: {eventPacket.NumarLocuri}</h3> }

            { isEventPacketOwner && (
                <div className="event-buttons">
                    <button
                        className="update-event-button"
                        onClick={ () => navigate("/update-event-packet-page", {state: {eventPacket}} ) }
                    >
                        Update
                    </button>
                    <button
                        className="delete-event-button"
                        onClick={ () => {
                            if (!window.confirm("Are you sure you want to delete this event packet?")) return;
                            onDelete(eventPacket.ID)
                        }}
                    >
                        Delete
                    </button>
                </div>
            )}
        </div>
    )
}

export default EventPacketCard