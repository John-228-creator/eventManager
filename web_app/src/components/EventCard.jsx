import {useNavigate} from "react-router-dom";


const EventCard = ({event, isOwner, onDelete, isClickable, isSelected, onToggle}) => {
    const navigate = useNavigate()

    const isEventOwner = event.ID_OWNER.toString() === localStorage.getItem('id')

    const handleClick = () => {
        if (isClickable) {
            onToggle(event.ID);
        }
    };

    return (
        <div
            className={`event-card ${isSelected ? "event-card-selected" : ""}`}
            style={{ cursor: isClickable ? "pointer" : "default" }}
            onClick={handleClick}
        >
            <h3 className="event-name">{event.Nume}</h3>
            <hr/>
            { isOwner && (
                <h3>
                    {isEventOwner
                        ? "Your event"
                        : `Owner id: ${event.ID_OWNER}`}
                </h3>
            )}
            { event.Locatie     && <h3>Locatie: {event.Locatie}</h3>          }
            { event.Descriere   && <h3>{event.Descriere}</h3>                 }
            { event.NumarLocuri && <h3>Numar Locuri: {event.NumarLocuri}</h3> }

            {isEventOwner && (
                <div className="event-buttons">
                    <button
                        className="update-event-button"
                        onClick={ () => navigate("/update-event-page", { state: {event} } ) }
                    >
                        Update
                    </button>

                    <button
                        className="delete-event-button"
                        onClick={ () => {
                            if (!window.confirm("Are you sure you want to delete this event?")) return;
                            onDelete(event.ID)
                        }}
                    >
                        Delete
                    </button>
                </div>
            )}
        </div>
    )
}

export default EventCard