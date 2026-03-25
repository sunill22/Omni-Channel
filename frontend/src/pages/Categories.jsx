{/*import React, { useEffect, useState } from "react";
import API from "../api";

const Categories = () => {

  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);

  // ================= FETCH CATEGORIES =================
  const fetchCategories = async () => {
    try {

      const res = await API.get("/categories");

      setCategories(res.data);

    } catch (error) {

      console.error("Error fetching categories:", error);

    } finally {

      setLoading(false);

    }
  };

  // ================= LOAD ON PAGE OPEN =================
  useEffect(() => {
    fetchCategories();
  }, []);

  return (
    <div className="container mt-4">

      <h2 className="fw-bold mb-4">Categories</h2>

      <div className="card shadow-sm">
        <div className="table-responsive">

          <table className="table table-hover">

            <thead>
              <tr>
                <th>#</th>
                <th>Category Name</th>
              </tr>
            </thead>

            <tbody>

              {loading ? (
                <tr>
                  <td colSpan="2" className="text-center">
                    Loading categories...
                  </td>
                </tr>
              ) : categories.length === 0 ? (
                <tr>
                  <td colSpan="2" className="text-center">
                    No categories found
                  </td>
                </tr>
              ) : (
                categories.map((cat, index) => (
                  <tr key={cat.id}>
                    <td>{index + 1}</td>
                    <td>{cat.name}</td>
                  </tr>
                ))
              )}

            </tbody>

          </table>

        </div>
      </div>

    </div>
  );
};

export default Categories;*/}


import React, { useEffect, useState } from "react";
import API from "../api";

const Categories = () => {

  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);

  // NEW STATE FOR ADD CATEGORY
  const [newCategory, setNewCategory] = useState("");

  // ================= FETCH CATEGORIES =================
  const fetchCategories = async () => {
    try {

      const res = await API.get("/categories");

      setCategories(res.data);

    } catch (error) {

      console.error("Error fetching categories:", error);

    } finally {

      setLoading(false);

    }
  };

  // ================= ADD CATEGORY =================
  const addCategory = async () => {

    if (!newCategory.trim()) {
      alert("Enter category name");
      return;
    }

    try {

      await API.post("/categories", {
        name: newCategory
      });

      alert("✅ Category added successfully");

      setNewCategory("");

      fetchCategories(); // refresh table

    } catch (error) {

      console.error("Error adding category:", error);
      alert("❌ Error adding category");

    }

  };

  // ================= LOAD ON PAGE OPEN =================
  useEffect(() => {
    fetchCategories();
  }, []);

  return (
    <div className="container mt-4">

      {/* HEADER WITH ADD BUTTON */}
      <div className="d-flex justify-content-between align-items-center mb-4">

        <h2 className="fw-bold">Categories</h2>

        <button
          className="btn btn-primary"
          data-bs-toggle="modal"
          data-bs-target="#addCategoryModal"
        >
          + Add Category
        </button>

      </div>

      <div className="card shadow-sm">
        <div className="table-responsive">

          <table className="table table-hover">

            <thead>
              <tr>
                <th>#</th>
                <th>Category Name</th>
              </tr>
            </thead>

            <tbody>

              {loading ? (
                <tr>
                  <td colSpan="2" className="text-center">
                    Loading categories...
                  </td>
                </tr>
              ) : categories.length === 0 ? (
                <tr>
                  <td colSpan="2" className="text-center">
                    No categories found
                  </td>
                </tr>
              ) : (
                categories.map((cat, index) => (
                  <tr key={cat.id}>
                    <td>{index + 1}</td>
                    <td>{cat.name}</td>
                  </tr>
                ))
              )}

            </tbody>

          </table>

        </div>
      </div>

      {/* ADD CATEGORY MODAL */}
      <div className="modal fade" id="addCategoryModal" tabIndex="-1">
        <div className="modal-dialog">
          <div className="modal-content">

            <div className="modal-header">
              <h5 className="modal-title">Add Category</h5>
              <button
                type="button"
                className="btn-close"
                data-bs-dismiss="modal"
              ></button>
            </div>

            <div className="modal-body">

              <input
                type="text"
                className="form-control"
                placeholder="Enter category name"
                value={newCategory}
                onChange={(e) => setNewCategory(e.target.value)}
              />

            </div>

            <div className="modal-footer">

              <button
                type="button"
                className="btn btn-secondary"
                data-bs-dismiss="modal"
              >
                Cancel
              </button>

              <button
                type="button"
                className="btn btn-success"
                onClick={addCategory}
                data-bs-dismiss="modal"
              >
                Add Category
              </button>

            </div>

          </div>
        </div>
      </div>

    </div>
  );
};

export default Categories;