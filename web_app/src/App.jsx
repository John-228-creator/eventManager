import { Route, createBrowserRouter, createRoutesFromElements, RouterProvider } from 'react-router-dom';

import AdminPage             from "./pages/AdminPage";
import MainLayout            from "./layouts/MainLayout.jsx";
import LoginForm             from "./pages/LoginForm.jsx";
import RegisterForm          from "./pages/RegisterForm.jsx";
import GuestPage             from "./pages/GuestPage.jsx";
import AddOwnerPage          from "./pages/AddOwnerPage.jsx";
import AddClientPage         from "./pages/AddClientPage.jsx";
import NotFoundPage          from "./pages/NotFoundPage.jsx";
import OwnerPage             from "./pages/OwnerPage.jsx";
import AddEventForm          from "./components/AddEventForm.jsx";
import AddEventPacketForm    from "./components/AddEventPacketForm.jsx";
import UpdateEventPage       from "./pages/UpdateEventPage.jsx";
import UpdateEventPacketPage from "./pages/UpdateEventPacketPage.jsx";


const router = createBrowserRouter(
    createRoutesFromElements(
        <Route path="/"                        element={<MainLayout     />} >
            <Route index                           element={<GuestPage            />} />
            <Route path="/admin"                   element={<AdminPage            />} />
            <Route path="/login"                   element={<LoginForm            />} />
            <Route path="/register"                element={<RegisterForm         />} />
            <Route path="/add-owner"               element={<AddOwnerPage         />} />
            <Route path="/add-client"              element={<AddClientPage        />} />
            <Route path="/owner-event"              element={<OwnerPage            />} />
            <Route path="/add-event"                element={<AddEventForm         />} />
            <Route path="/add-event-packet"         element={<AddEventPacketForm   />} />
            <Route path="/update-event-page"        element={<UpdateEventPage      />} />
            <Route path="/update-event-packet-page" element={<UpdateEventPacketPage/>} />
            <Route path="*"                        element={<NotFoundPage         />} />
        </Route>
    )
)

const App = () => {
    return (
        <>
            <RouterProvider router={router} />
        </>
    )
}

export default App;