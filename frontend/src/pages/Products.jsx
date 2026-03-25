import React, { useEffect, useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import API from "../api";
import "./Product.css";

const Products = () => {

  const [products, setProducts] = useState([]);
  const [activeMenu, setActiveMenu] = useState(null);

  const [page, setPage] = useState(1);
  const limit = 10;

  const token = localStorage.getItem("token");

  const user = JSON.parse(localStorage.getItem("user"));
  const role = user?.role;

  const navigate = useNavigate();
  const location = useLocation();

  const fetchProducts = async () => {
    try {
      const skip = (page - 1) * limit;
      const query = location.search;
      const separator = query ? "&" : "?";
      const url = `/products${query}${separator}skip=${skip}&limit=${limit}`;

      const response = await API.get(url, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      });

      setProducts(response.data);

    } catch (error) {
      console.error("Error fetching products:", error);
    }
  };

  useEffect(() => {
    fetchProducts();
  }, [page]);

  useEffect(() => {
    setPage(1);
  }, [location.search]);

  useEffect(() => {
    fetchProducts();
  }, [location.search]);

  const handleView = (product) => {
    navigate(`/product-details/${product.id}`, {
      state: { product }
    });
    setActiveMenu(null);
  };

  const handleEdit = (product) => {

    if (role !== "ADMIN" && role !== "SUPER_ADMIN") {
      alert("❌ Only Admin can edit products");
      return;
    }

    navigate("/add-product", {
      state: { editProduct: product }
    });

    setActiveMenu(null);
  };

  const handleDelete = async (id) => {

    if (role !== "ADMIN" && role !== "SUPER_ADMIN") {
      alert("❌ Only Admin can delete products");
      return;
    }

    if (window.confirm("Are you sure you want to delete this product?")) {
      try {
        await API.delete(`/products/${id}`, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });

        alert("Product Deleted ✅");
        fetchProducts();
        setActiveMenu(null);

      } catch (error) {
        console.error("Error deleting product:", error);
      }
    }
  };

  useEffect(() => {
    const closeMenu = () => setActiveMenu(null);
    window.addEventListener("click", closeMenu);
    return () => window.removeEventListener("click", closeMenu);
  }, []);

  return (
    <div className="container mt-4">

      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold text-dark">Products</h2>

        <div className="d-flex gap-2">

          {(role === "ADMIN" || role === "SUPER_ADMIN") && (
            <button
              className="btn btn-outline-primary"
              onClick={() => navigate("/product-filter")}
            >
              🔍 Filter
            </button>
          )}

          {(role === "ADMIN" || role === "SUPER_ADMIN") && (
            <Link
              to="/add-product"
              className="btn btn-success"
            >
              + Add Product
            </Link>
          )}

        </div>
      </div>

      <div className="card shadow-sm border-0">
        <div className="table-responsive">
          <table className="table table-hover align-middle">

            <thead className="bg-light">
              <tr>
                <th>#</th>
                <th>Image</th>
                <th>Name</th>
                <th>Brand</th>
                <th>SKU</th>
                <th>Category</th>
                <th>Price</th>
                <th>Stock</th>
                <th className="text-center">Actions</th>
              </tr>
            </thead>

            <tbody>
              {products.map((product, index) => (
                <tr key={product.id}>
                  <td>{(page - 1) * limit + index + 1}</td>

                  <td>
                    {product.image_url ? (
                      <img
                        src={product.image_url}
                        alt={product.name}
                        width="50"
                        height="50"
                        style={{
                          objectFit: "cover",
                          borderRadius: "6px"
                        }}
                      />
                    ) : (
                      <div style={{
                        width: "50px",
                        height: "50px",
                        background: "#eee",
                        borderRadius: "6px",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center"
                      }}>
                        No Img
                      </div>
                    )}
                  </td>

                  <td>{product.name}</td>
                  <td>{product.brand || "-"}</td>
                  <td>{product.sku}</td>
                  <td>{product.category}</td>
                  <td>₹{product.price}</td>

                  <td>
                    {product.stock > 0
                      ? <span className="badge bg-success">In Stock</span>
                      : <span className="badge bg-danger">Out of Stock</span>
                    }
                  </td>

                  <td className="text-center">
                    <div
                      className="dropdown-wrapper"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <button
                        className="btn-menu-trigger"
                        onClick={() =>
                          setActiveMenu(
                            activeMenu === product.id
                              ? null
                              : product.id
                          )
                        }
                      >
                        ⋮
                      </button>

                      {activeMenu === product.id && (
                        <div className="custom-actions-menu shadow">

                          <button onClick={() => handleView(product)}>
                            👁 View
                          </button>

                          {(role === "ADMIN" || role === "SUPER_ADMIN") && (
                            <>
                              <button onClick={() => handleEdit(product)}>
                                ✏️ Edit
                              </button>

                              <div className="menu-separator"></div>

                              <button
                                className="text-danger"
                                onClick={() => handleDelete(product.id)}
                              >
                                🗑 Delete
                              </button>
                            </>
                          )}

                        </div>
                      )}

                    </div>
                  </td>
                </tr>
              ))}
            </tbody>

          </table>

          {products.length === 0 && (
            <div className="text-center p-4">
              No products found
            </div>
          )}

        </div>
      </div>

      <div className="d-flex justify-content-center align-items-center mt-4 gap-3">
        <button
          className="btn btn-outline-primary"
          disabled={page === 1}
          onClick={() => setPage(page - 1)}
        >
          ← Previous
        </button>

        <span className="fw-bold">
          Page {page}
        </span>

        <button
          className="btn btn-outline-primary"
          disabled={products.length < limit}
          onClick={() => setPage(page + 1)}
        >
          Next →
        </button>
      </div>

    </div>
  );
};

export default Products;