import { useEffect, useState } from "react";
import "./Users.css";

function Users() {
  const [users, setUsers] = useState([]);
  const [activeMenu, setActiveMenu] = useState(null);

  // ✅ SAFE USER PARSE
  const currentUser =
    JSON.parse(localStorage.getItem("user")) || {};

  useEffect(() => {
    fetchUsers();
  }, []);

  // ✅ FIXED FETCH USERS WITH TOKEN
  const fetchUsers = async () => {
    try {
      const token = localStorage.getItem("token");

      const res = await fetch("http://localhost:8000/users", {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await res.json();

      console.log("USERS DATA:", data);

      setUsers(Array.isArray(data) ? data : []);

    } catch (err) {
      console.error("Error fetching users", err);
    }
  };

  // ❌ Restrict page access
  if (!["ADMIN", "SUPER_ADMIN"].includes(currentUser?.role)) {
    return <h3 style={{ textAlign: "center" }}>Access Denied</h3>;
  }

  return (
    <div className="users-page">
      <h2>User Management</h2>

      {/* ✅ DEBUG COUNT */}
      <p>Total Users: {users.length}</p>

      <table className="users-table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Contact</th>
            <th>DOB</th>
            <th>Action</th>
          </tr>
        </thead>

        <tbody>
          {users.length > 0 ? (
            users.map((user, index) => (
              <tr key={index}>
                <td>{user.name}</td>
                <td>{user.email}</td>
                <td>{user.contact_number}</td>
                <td>{user.dob}</td>

                <td style={{ position: "relative" }}>
                  {/* 3 DOT BUTTON */}
                  <button
                    className="dots-btn"
                    onClick={() =>
                      setActiveMenu(
                        activeMenu === user.id ? null : user.id
                      )
                    }
                  >
                    ⋮
                  </button>

                  {/* DROPDOWN MENU */}
                  {activeMenu === user.id && (
                    <div className="dropdown-menu">
                      <p onClick={() => alert(`View ${user.name}`)}>
                        View
                      </p>

                      <p onClick={() => alert(`Edit ${user.name}`)}>
                        Edit
                      </p>

                      <p onClick={() => alert(`Delete ${user.name}`)}>
                        Delete
                      </p>
                    </div>
                  )}
                </td>
              </tr>
            ))
          ) : (
            <tr>
              <td colSpan="5" style={{ textAlign: "center" }}>
                No users found
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

export default Users;
