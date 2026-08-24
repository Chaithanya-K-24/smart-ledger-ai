import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import API from "../services/api";
import Swal from "sweetalert2";
import "../styles/Members.css";

function Members() {
  const [members, setMembers] = useState([]);
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetchMembers();
  }, []);

  const fetchMembers = async () => {
    try {
      const res = await API.get("/members");
      setMembers(res.data);
    } catch (error) {
      console.log(error);

      Swal.fire({
        icon: "error",
        title: "Failed to Load Members",
        text: "Something went wrong.",
        confirmButtonColor: "#6d3df5",
      });
    }
  };

  /* =====================================================
     ADD MEMBER (MODERN SWEETALERT FORM)
  ===================================================== */
  const addMember = async () => {
    const { value } = await Swal.fire({
      title: "Add New Member",
      html: `
        <input id="swal-first" class="swal2-input" placeholder="First Name">
        <input id="swal-last" class="swal2-input" placeholder="Last Name">
        <input id="swal-email" class="swal2-input" placeholder="Email">
        <input id="swal-phone" class="swal2-input" placeholder="Phone">
        <input id="swal-club" class="swal2-input" placeholder="Club ID (club_001)">
      `,
      focusConfirm: false,
      showCancelButton: true,
      confirmButtonText: "Create Member",
      confirmButtonColor: "#6d3df5",
      preConfirm: () => {
        return {
          firstName: document.getElementById("swal-first").value,
          lastName: document.getElementById("swal-last").value,
          email: document.getElementById("swal-email").value,
          phone: document.getElementById("swal-phone").value,
          clubId: document.getElementById("swal-club").value,
        };
      },
    });

    if (!value) return;

    try {
      const nextNumber = members.length + 1;
      const memberId = "mem_" + String(nextNumber).padStart(3, "0");

      await API.post("/members", {
        id: memberId,
        ...value,
        amcStatus: "active",
        staffId: "staff_001",
        pendingAmount: 0,
      });

      Swal.fire({
        icon: "success",
        title: "Member Added Successfully",
        text: "New member created.",
        confirmButtonColor: "#6d3df5",
      });

      fetchMembers();
    } catch (error) {
      Swal.fire({
        icon: "error",
        title: "Add Failed",
        text: "Please try again.",
        confirmButtonColor: "#6d3df5",
      });
    }
  };

  /* =====================================================
     EDIT MEMBER (MODERN SWEETALERT FORM)
  ===================================================== */
  const editMember = async (member) => {
    const { value } = await Swal.fire({
      title: "Edit Member",
      html: `
        <input id="swal-first" class="swal2-input" value="${member.firstName}">
        <input id="swal-last" class="swal2-input" value="${member.lastName}">
        <input id="swal-email" class="swal2-input" value="${member.email}">
        <input id="swal-phone" class="swal2-input" value="${member.phone}">
        <input id="swal-club" class="swal2-input" value="${member.clubId}">
      `,
      showCancelButton: true,
      confirmButtonText: "Update Member",
      confirmButtonColor: "#6d3df5",
      preConfirm: () => {
        return {
          firstName: document.getElementById("swal-first").value,
          lastName: document.getElementById("swal-last").value,
          email: document.getElementById("swal-email").value,
          phone: document.getElementById("swal-phone").value,
          clubId: document.getElementById("swal-club").value,
        };
      },
    });

    if (!value) return;

    try {
      await API.put(`/members/${member.id}`, {
        ...value,
        amcStatus: member.amcStatus,
        staffId: member.staffId,
        pendingAmount: member.pendingAmount,
      });

      Swal.fire({
        icon: "success",
        title: "Member Updated Successfully",
        text: "Changes saved successfully.",
        confirmButtonColor: "#6d3df5",
      });

      fetchMembers();
    } catch (error) {
      Swal.fire({
        icon: "error",
        title: "Update Failed",
        text: "Please try again.",
        confirmButtonColor: "#6d3df5",
      });
    }
  };

  /* =====================================================
     DELETE MEMBER (CONFIRM MODAL)
  ===================================================== */
  const deleteMember = async (id) => {
    const result = await Swal.fire({
      title: "Delete Member?",
      text: "This action cannot be undone.",
      icon: "warning",
      showCancelButton: true,
      confirmButtonText: "Yes, Delete",
      cancelButtonText: "Cancel",
      confirmButtonColor: "#ef4444",
    });

    if (!result.isConfirmed) return;

    try {
      await API.delete(`/members/${id}`);

      Swal.fire({
        icon: "success",
        title: "Member Deleted",
        text: "Member removed successfully.",
        confirmButtonColor: "#6d3df5",
      });

      fetchMembers();
    } catch (error) {
      Swal.fire({
        icon: "error",
        title: "Delete Failed",
        text: "Please try again.",
        confirmButtonColor: "#6d3df5",
      });
    }
  };

  /* =====================================================
     FILTER
  ===================================================== */
  const filteredMembers = members.filter((member) => {
    const value = search.toLowerCase();

    return (
      (member.id || "").toLowerCase().includes(value) ||
      (member.memberId || "").toLowerCase().includes(value) ||
      `${member.firstName || ""} ${member.lastName || ""}`
        .toLowerCase()
        .includes(value)
    );
  });

  const activeMembers = members.filter(
    (m) => m.amcStatus === "active"
  ).length;

  const pendingMembers = members.filter(
    (m) => m.amcStatus !== "active"
  ).length;

  const totalPending = members.reduce(
    (sum, m) => sum + (m.pendingAmount || 0),
    0
  );

  /* =====================================================
     UI
  ===================================================== */
  return (
    <>
      <Navbar />

      <div className="members-page">

        <div className="hero-card">
          <div>
            <span className="hero-tag">✨ Smart Ledger AI</span>
            <h1>Members Management</h1>
            <p>
              Manage all registered members, memberships and AMC status
              from one intelligent workspace.
            </p>
          </div>

          <button className="add-btn" onClick={addMember}>
            + Add Member
          </button>
        </div>

        <div className="summary-grid">
          <div className="summary-card">
            <h4>Total Members</h4>
            <h2>{members.length}</h2>
          </div>

          <div className="summary-card">
            <h4>Active AMC</h4>
            <h2>{activeMembers}</h2>
          </div>

          <div className="summary-card">
            <h4>Pending AMC</h4>
            <h2>{pendingMembers}</h2>
          </div>

          <div className="summary-card">
            <h4>Total Pending</h4>
            <h2>₹{totalPending}</h2>
          </div>
        </div>

        <div className="table-card">

          <div className="table-header">
            <input
              type="text"
              placeholder="🔍 Search member"
              className="search-box"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />

            <span className="member-count">
              {filteredMembers.length} Members
            </span>
          </div>

          <table className="members-table">

            <thead>
              <tr>
                <th>Member</th>
                <th>Member No</th>
                <th>Club</th>
                <th>Phone</th>
                <th>AMC Status</th>
                <th>Pending</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {filteredMembers.length > 0 ? (
                filteredMembers.map((member) => (
                  <tr key={member.id}>

                    <td>
                      <div className="member-info">
                        <div className="member-avatar">
                          {member.firstName?.charAt(0).toUpperCase()}
                        </div>
                        <div>
                          <h4>
                            {member.firstName} {member.lastName}
                          </h4>
                          <p>{member.email}</p>
                        </div>
                      </div>
                    </td>

                    <td>{member.memberId}</td>

                    <td>
                      <span className="club-badge">
                        {member.clubId}
                      </span>
                    </td>

                    <td>{member.phone}</td>

                    <td>
                      <span
                        className={
                          member.amcStatus === "active"
                            ? "status-active"
                            : "status-overdue"
                        }
                      >
                        {member.amcStatus}
                      </span>
                    </td>

                    <td>
                      {member.pendingAmount > 0 ? (
                        <span className="pending-amount">
                          ₹{member.pendingAmount}
                        </span>
                      ) : (
                        <span className="paid-text">Paid</span>
                      )}
                    </td>

                    <td>
                      <div className="action-buttons">
                        <button
                          className="edit-btn"
                          onClick={() => editMember(member)}
                        >
                          Edit
                        </button>

                        <button
                          className="delete-btn"
                          onClick={() => deleteMember(member.id)}
                        >
                          Delete
                        </button>
                      </div>
                    </td>

                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="7" className="empty-state">
                    No Members Found
                  </td>
                </tr>
              )}
            </tbody>

          </table>

        </div>

      </div>
    </>
  );
}

export default Members;