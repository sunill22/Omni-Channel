import React, { useEffect, useState } from "react";

function AdminManagement() {
  const [users, setUsers] = useState([]);

  const token = localStorage.getItem("token");

  // =========================
  // FETCH USERS
  // =========================
  const fetchUsers = async () => {
    try {
      const response = await fetch("http://localhost:8000/users", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();
      setUsers(data);
    } catch (error) {
      console.error("Error fetching users:", error);
    }
  };

  // =========================
  // PROMOTE USER → ADMIN
  // =========================
  const promoteToAdmin = async (id) => {
    try {
      await fetch(`http://localhost:8000/users/${id}/make-admin`, {
        method: "PUT",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      alert("User promoted to ADMIN");
      fetchUsers();
    } catch (error) {
      console.error(error);
    }
  };

  // =========================
  // DELETE USER
  // =========================
  const deleteUser = async (id) => {
    try {
      await fetch(`http://localhost:8000/users/${id}`, {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      alert("User deleted");
      fetchUsers();
    } catch (error) {
      console.error(error);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  return (
    <div style={{ padding: "30px" }}>
      <h2>Admin Management</h2>

      <table border="1" cellPadding="10" style={{ marginTop: "20px", width: "100%" }}>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Email</th>
            <th>Role</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {users.map((user) => (
            <tr key={user.id}>
              <td>{user.id}</td>
              <td>{user.name}</td>
              <td>{user.email}</td>
              <td>{user.role}</td>

              <td>
                {user.role === "USER" && (
                  <button onClick={() => promoteToAdmin(user.id)}>
                    Make Admin
                  </button>
                )}

                <button
                  onClick={() => deleteUser(user.id)}
                  style={{ marginLeft: "10px", color: "red" }}
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default AdminManagement;