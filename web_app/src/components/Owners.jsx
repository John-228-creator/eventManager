import { useState, useEffect } from "react";
import {deleteOwnerByEmail, getAllOwners} from "../api/authApi.js";
import OwnerCard from "./OwnerCard.jsx";


const Owners = () => {
    const [owners, setOwners] = useState([]);
    useEffect(() => {
        const fetchAllOwners = async () => {
            const allOwners = await getAllOwners();
            setOwners(allOwners);
        }
        fetchAllOwners();
    }, []);

    const handleDeleteOwner = async (email) => {
        try {
            const res = await deleteOwnerByEmail(email);
            console.log('deleteOwner succes for', email);
            setOwners(prev => prev.filter(owner => owner.email !== email));
            return res.data;
        }
        catch (error) {
            console.error('deleteOwner failed: ', error);
        }
    }

    return (
        <>
            <h1 className="user-text">Owners Section</h1>
            {owners.map( (owner) => (
                <OwnerCard
                    key={owner.id}
                    ownerData={owner}
                    onDelete={handleDeleteOwner}/>
            ) )}
        </>
    );
};


export default Owners;