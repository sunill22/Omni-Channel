import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

const ProductDetails = () => {

  const location = useLocation();
  const navigate = useNavigate();
  const product = location.state?.product;

  // Track selected image and whether it's main or variant
  const [selectedImage, setSelectedImage] = useState(product?.image_url);
  const [selectedVariant, setSelectedVariant] = useState(null);

  if (!product) {
    return (
      <div className="container mt-5 text-center">
        <h3>Product not found</h3>
        <button
          className="btn btn-primary mt-3"
          onClick={() => navigate("/products")}
        >
          Back to Products
        </button>
      </div>
    );
  }

  // Handle image click: main product or variant
  const handleImageClick = (imageUrl, variant = null) => {
    setSelectedImage(imageUrl);
    setSelectedVariant(variant);
  };

  return (
    <div className="container mt-4">

      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold">Product Details</h2>
        <button
          className="btn btn-outline-secondary"
          onClick={() => navigate("/products")}
        >
          ← Back to List
        </button>
      </div>

      <div className="card shadow-sm border-0 p-4">
        <div className="row">

          {/* MAIN IMAGE / VARIANT IMAGE */}
          <div className="col-md-5 text-center mb-4 mb-md-0">
            <div
              className="border rounded p-3 bg-light d-flex align-items-center justify-content-center"
              style={{ minHeight: "400px" }}
            >
              {selectedImage ? (
                <img
                  src={selectedImage}
                  alt={selectedVariant ? selectedVariant.variant_value : product.name}
                  className="img-fluid rounded"
                  style={{ maxHeight: "350px", objectFit: "contain" }}
                />
              ) : (
                <div className="text-muted">No Image Available</div>
              )}
            </div>

            {/* IMAGE THUMBNAILS */}
            <div className="d-flex gap-2 mt-3 justify-content-center flex-wrap">
              {/* Main product image thumbnail */}
              {product.image_url && (
                <img
                  src={product.image_url}
                  alt="Main"
                  width="60"
                  height="60"
                  style={{
                    objectFit: "cover",
                    cursor: "pointer",
                    borderRadius: "6px",
                    border:
                      selectedImage === product.image_url
                        ? "2px solid #007bff"
                        : "1px solid #ccc"
                  }}
                  onClick={() => handleImageClick(product.image_url, null)}
                />
              )}

              {/* Variant images */}
              {product.variants && product.variants.map((variant) => (
                variant.image && (
                  <img
                    key={variant.id}
                    src={variant.image}
                    alt={variant.variant_value}
                    width="60"
                    height="60"
                    style={{
                      objectFit: "cover",
                      cursor: "pointer",
                      borderRadius: "6px",
                      border:
                        selectedImage === variant.image
                          ? "2px solid #007bff"
                          : "1px solid #ccc"
                    }}
                    onClick={() => handleImageClick(variant.image, variant)}
                  />
                )
              ))}
            </div>
          </div>

          {/* PRODUCT INFO / VARIANT INFO */}
          <div className="col-md-7">
            <div className="ps-md-4">

              {/* Category */}
              <span className="badge bg-primary-subtle text-primary mb-2 px-3 py-2">
                {product.category || "General"}
              </span>

              {/* Name */}
              <h1 className="fw-bold mb-1">
                {selectedVariant ? `${product.name} - ${selectedVariant.variant_value}` : product.name}
              </h1>

              {/* SKU */}
              <p className="text-muted mb-4">
                SKU: <code className="fw-bold">
                  {selectedVariant ? selectedVariant.sku : product.sku}
                </code>
              </p>

              <div className="row mb-4">
                <div className="col-6">
                  <label className="text-muted small d-block">Price</label>
                  <h3 className="text-success fw-bold">
                    ₹{selectedVariant ? selectedVariant.price : product.price}
                  </h3>
                </div>

                <div className="col-6">
                  <label className="text-muted small d-block">
                    Availability
                  </label>
                  <span
                    className={`badge px-3 py-2 ${
                      (selectedVariant ? selectedVariant.stock : product.stock) > 0
                        ? "bg-success-subtle text-success"
                        : "bg-danger-subtle text-danger"
                    }`}
                  >
                    {(selectedVariant ? selectedVariant.stock : product.stock) > 0
                      ? `${selectedVariant ? selectedVariant.stock : product.stock} In Stock`
                      : "Out of Stock"}
                  </span>
                </div>
              </div>

              <hr />

              {/* Variant Details */}
              {selectedVariant && (
                <div className="mb-4">
                  <h5 className="fw-bold">Variant Details</h5>
                  <p>
                    <strong>{selectedVariant.variant_name}:</strong> {selectedVariant.variant_value}
                  </p>
                </div>
              )}

              {/* Main Product Details */}
              {!selectedVariant && product.variants && product.variants.length > 0 && (
                <div className="mb-4">
                  <h5 className="fw-bold">Available Variants</h5>
                  {product.variants.map((variant) => (
                    <div key={variant.id} className="mb-2">
                      {variant.variant_name}: <strong>{variant.variant_value}</strong>
                    </div>
                  ))}
                </div>
              )}

              <div className="mb-4">
                <h5 className="fw-bold">Brand</h5>
                <p>{product.brand || "N/A"}</p>
              </div>

              <div className="mb-4">
                <h5 className="fw-bold">Description</h5>
                <p style={{ lineHeight: "1.6" }}>
                  {product.description || "No description provided."}
                </p>
              </div>

            </div>
          </div>

        </div>
      </div>

    </div>
  );
};

export default ProductDetails;