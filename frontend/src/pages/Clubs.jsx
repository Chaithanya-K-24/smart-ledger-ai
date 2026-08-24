import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import API from "../services/api";
import Swal from "sweetalert2";
import "../styles/Clubs.css";

function Clubs() {
  const [clubs, setClubs] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [search, setSearch] = useState("");

  const [formData, setFormData] = useState({
    id: "",
    title: "",
    phone: "",
    status: "active",
  });

  useEffect(() => {
    fetchClubs();
  }, []);

  const fetchClubs = async () => {
    try {
      const res = await API.get("/clubs");
      setClubs(res.data);
    } catch (error) {
      console.log(error);

      Swal.fire({
        icon: "error",
        title: "Unable to Load Clubs",
        text: "Something went wrong.",
        confirmButtonColor: "#6d3df5",
      });
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const saveClub = async () => {
    if (!formData.title.trim()) {
      Swal.fire({
        icon: "warning",
        title: "Club Name Required",
        text: "Please enter a club name.",
        confirmButtonColor: "#6d3df5",
      });
      return;
    }

    if (!formData.phone.trim()) {
      Swal.fire({
        icon: "warning",
        title: "Phone Number Required",
        text: "Please enter a phone number.",
        confirmButtonColor: "#6d3df5",
      });
      return;
    }

    if (!/^[0-9]{10}$/.test(formData.phone)) {
      Swal.fire({
        icon: "error",
        title: "Invalid Phone Number",
        text: "Phone number must contain exactly 10 digits.",
        confirmButtonColor: "#6d3df5",
      });
      return;
    }

    try {
      if (editingId) {
        await API.put(`/clubs/${editingId}`, formData);

        Swal.fire({
          icon: "success",
          title: "Club Updated Successfully",
          text: "Your changes have been saved.",
          confirmButtonColor: "#6d3df5",
        });
      } else {
        const nextNumber = clubs.length + 1;

        const clubId =
          "club_" + String(nextNumber).padStart(3, "0");

        await API.post("/clubs", {
          ...formData,
          id: clubId,
        });

        Swal.fire({
          icon: "success",
          title: "Club Updated Successfully",
          text: "Changes have been saved successfully.",
          confirmButtonColor: "#6d3df5",
        });
      }

      setFormData({
        id: "",
        title: "",
        phone: "",
        status: "active",
      });

      setEditingId(null);

      fetchClubs();
    } catch (error) {
      console.log(error);

      Swal.fire({
        icon: "error",
        title: "Operation Failed",
        text: "Please try again.",
        confirmButtonColor: "#6d3df5",
      });
    }
  };

  const editClub = (club) => {
    setEditingId(club.id);

    setFormData({
      id: club.id,
      title: club.title,
      phone: club.phone,
      status: club.status,
    });

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  const deleteClub = async (id) => {
    const result = await Swal.fire({
      title: "Delete Club?",
      text: "This action cannot be undone.",
      icon: "warning",
      showCancelButton: true,
      confirmButtonText: "Delete",
      cancelButtonText: "Cancel",
      confirmButtonColor: "#ef4444",
      cancelButtonColor: "#6d3df5",
    });

    if (!result.isConfirmed) return;

    try {
      await API.delete(`/clubs/${id}`);

      Swal.fire({
        icon: "success",
        title: "Club Deleted",
        text: "The club has been removed successfully.",
        confirmButtonColor: "#6d3df5",
      });

      fetchClubs();
    } catch (error) {
      console.log(error);

      Swal.fire({
        icon: "error",
        title: "Delete Failed",
        text: "Please try again.",
        confirmButtonColor: "#6d3df5",
      });
    }
  };

  const filteredClubs = clubs.filter((club) => {
    const value = search.toLowerCase();

    return (
      (club.id || "").toLowerCase().includes(value) ||
      (club.title || "").toLowerCase().includes(value) ||
      (club.phone || "").toLowerCase().includes(value)
    );
  });
    return (
    <>
      <Navbar />

      <div className="clubs-page">

        <div className="clubs-header">

          <div>

            <span className="page-badge">
              🏢 Smart Ledger AI
            </span>

            <h1>Club Management</h1>

            <p>
              Manage all clubs, update information and organize
              members from one centralized workspace.
            </p>

          </div>

          <div className="stats-container">

            <div className="stat-box">

              <h2>{clubs.length}</h2>

              <span>Total Clubs</span>

            </div>

            <div className="stat-box">

              <h2>
                {
                  clubs.filter(
                    (club) => club.status === "active"
                  ).length
                }
              </h2>

              <span>Active Clubs</span>

            </div>

          </div>

        </div>

        <div className="club-form-card">

          <h3>
            {editingId
              ? "Update Club"
              : "Create New Club"}
          </h3>

          <div className="club-form">

            <input
              type="text"
              name="title"
              placeholder="Enter Club Name"
              value={formData.title}
              onChange={handleChange}
            />

            <input
              type="text"
              name="phone"
              placeholder="Enter Phone Number"
              value={formData.phone}
              onChange={handleChange}
            />

            <button onClick={saveClub}>

              {editingId
                ? "Update Club"
                : "Add Club"}

            </button>

          </div>

        </div>

        <div className="search-container">

          <input
            type="text"
            placeholder="🔍 Search by Club ID, Club Name or Phone Number"
            value={search}
            onChange={(e) =>
              setSearch(e.target.value)
            }
          />

        </div>

        <div className="clubs-table">

          <table>

            <thead>

              <tr>

                <th>Club ID</th>

                <th>Club Name</th>

                <th>Phone</th>

                <th>Status</th>

                <th>Actions</th>

              </tr>

            </thead>

            <tbody>

              {filteredClubs.length > 0 ? (

                filteredClubs.map((club) => (

                  <tr key={club.id}>

                    <td className="club-id">
                      {club.id}
                    </td>

                    <td>{club.title}</td>

                    <td>{club.phone}</td>

                    <td>

                      <span
                        className={`status ${club.status}`}
                      >
                        {club.status}
                      </span>

                    </td>

                    <td>

                      <div className="action-buttons">

                        <button
                          className="edit-btn"
                          onClick={() =>
                            editClub(club)
                          }
                        >
                          Edit
                        </button>

                        <button
                          className="delete-btn"
                          onClick={() =>
                            deleteClub(club.id)
                          }
                        >
                          Delete
                        </button>

                      </div>

                    </td>

                  </tr>

                ))

              ) : (

                <tr>

                  <td
                    colSpan="5"
                    className="no-data"
                  >

                    No Clubs Found

                  </td>

                </tr>

              )}

            </tbody>

          </table>

        </div>

        <div className="recent-card">

          <h2>
            Recent Activity
          </h2>

          <div className="recent-item">

            <span>🏢</span>

            <div>

              <h4>
                Clubs Loaded Successfully
              </h4>

              <p>
                Connected with Smart Ledger AI database.
              </p>

            </div>

          </div>

          <div className="recent-item">

            <span>✨</span>

            <div>

              <h4>
                Ready to Manage Clubs
              </h4>

              <p>
                Add, update and organize club information.
              </p>

            </div>

          </div>

        </div>

      </div>

    </>
  );

}

export default Clubs;