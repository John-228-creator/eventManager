import Owners from "../components/Owners";
import Clients from "../components/Clients";
import { useNavigate } from "react-router-dom";
import '../styles/AdminPage.css'


const AdminPage = () => {
    const navigate = useNavigate();
    return (
        <>
            <Owners />

            <button
                className="add-user-button"
                onClick={ () => {navigate('/add-owner')} }>
                    Add Owner
            </button>

            <Clients />

            <button
                className="add-user-button"
                onClick={ () => {navigate('/add-client')} }>
                    Add Client
            </button>
        </>
    )
}

export default AdminPage;