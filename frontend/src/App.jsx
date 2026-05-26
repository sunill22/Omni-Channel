import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useLocation,
} from "react-router-dom";

import Header from "./components/Header";
import Sidebar from "./components/Sidebar";
import ProtectedRoute from "./components/ProtectedRoute";
import PlatformSync from "./pages/PlatformSync";
import Home from "./pages/Home";
import Products from "./pages/Products";
import AddProduct from "./pages/AddProduct";
import ProductDetails from "./pages/ProductDetails";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Dashboard from "./pages/Dashboard";
import Profile from "./pages/Profile";
import ProductFilter from "./pages/ProductFilter";
import VariantPage from "./pages/VariantPage";
import Categories from "./pages/Categories";
import AdminManagement from "./pages/AdminManagement";
import PublishStatus from "./pages/PublishStatus";
import Orders from "./pages/Orders";

// ✅ NEW IMPORT
import Landing from "./pages/Landing";
import Inventory from "./pages/Inventory";

// ============================
// Layout Wrapper
// ============================
const Layout = ({ children }) => {
  const location = useLocation();

  // ✅ UPDATED (added "/" for landing page)
  const hideHeaderRoutes = ["/login", "/signup", "/"];

  const isAuthPage = hideHeaderRoutes.includes(location.pathname);

  return (
    <div
      className="app-container"
      style={{
        display: "flex",
        flexDirection: "column",
        height: "100vh",
      }}
    >
      {!isAuthPage && <Header />}

      <div
        className="main-layout"
        style={{
          display: "flex",
          flex: 1,
          overflow: "hidden",
        }}
      >
        {!isAuthPage && <Sidebar />}

        <main
          className="content-area"
          style={{
            flex: 1,
            marginLeft: isAuthPage ? "0px" : "240px",
            padding: isAuthPage ? "0px" : "20px",
            overflowY: "auto",
            backgroundColor: isAuthPage ? "#fff" : "#f4f7fe",
          }}
        >
          {children}
        </main>
      </div>
    </div>
  );
};

// ============================
// Main App
// ============================

function App() {
  return (
    <BrowserRouter>
      <Routes>

        {/* WITHOUT HEADER/SIDEBAR */}
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        
        {/* WITH LAYOUT */}
        <Route
          path="*"
          element={
            <Layout>
              <Routes>

                <Route path="/product-filter" element={<ProductFilter />} />

                <Route
                  path="/dashboard"
                  element={
                    <ProtectedRoute allowedRoles={["USER", "ADMIN", "SUPER_ADMIN"]}>
                      <Dashboard />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/home"
                  element={
                    <ProtectedRoute allowedRoles={["USER", "ADMIN", "SUPER_ADMIN"]}>
                      <Home />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/products"
                  element={
                    <ProtectedRoute allowedRoles={["USER", "ADMIN", "SUPER_ADMIN"]}>
                      <Products />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/product-details/:id"
                  element={
                    <ProtectedRoute allowedRoles={["USER", "ADMIN", "SUPER_ADMIN"]}>
                      <ProductDetails />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/add-product"
                  element={
                    <ProtectedRoute allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
                      <AddProduct />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/product/:id/variants"
                  element={
                    <ProtectedRoute allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
                      <VariantPage />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/categories"
                  element={
                    <ProtectedRoute allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
                      <Categories />
                    </ProtectedRoute>
                  }
                />

                {/* ✅ FIXED ORDERS */}
                <Route
                  path="/orders"
                  element={
                    <ProtectedRoute allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
                      <Orders />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/inventory"
                  element={
                    <ProtectedRoute allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
                      <Inventory />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/users"
                  element={
                    <ProtectedRoute allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
                      <div style={{ padding: "30px" }}>Customers Page</div>
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/profile"
                  element={
                    <ProtectedRoute allowedRoles={["USER", "ADMIN", "SUPER_ADMIN"]}>
                      <Profile />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/admin-management"
                  element={
                    <ProtectedRoute allowedRoles={["SUPER_ADMIN"]}>
                      <AdminManagement />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/platform-sync"
                  element={
                    <ProtectedRoute allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
                      <PlatformSync />
                    </ProtectedRoute>
                  }
                />

                <Route path="/publish-status" element={<PublishStatus />} />

                <Route
                  path="*"
                  element={<div style={{ padding: "30px" }}>Page Not Found</div>}
                />

              </Routes>
            </Layout>
          }
        />

      </Routes>
    </BrowserRouter>
  );
}
export default App;