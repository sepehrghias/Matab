import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import './App.css';
import Login from './components/login';
import Layout from './components/layout';
import Drugs from './components/drugs';
import Patients from './components/Patients';
import PatientForm from './components/PatientForm';
import PatientDetail from './components/PatientDetail';
import Register from './components/Register';
import Dashboard from './components/Dashboard';
import Warehouses from './components/Warehouses';
import InventoryItems from './components/InventoryItems';
import InventoryTransactions from './components/InventoryTransactions';
import InventoryTransactionDetail from './components/InventoryTransactionDetail';
import AddStock from './components/AddStock';
import Prescriptions from './components/Prescriptions';
import CreatePrescription from './components/CreatePrescription';
import FinanceSummary from './components/FinanceSummary';
import MonthlyIncome from './components/MonthlyIncome';

const PrivateRoute = ({ children }) => {
    const token = localStorage.getItem('token');
    return token ? children : <Navigate to="/login" />;
};

function App() {
    return (
        <Router>
            <Routes>
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />

                <Route path="/" element={
                    <PrivateRoute>
                        <Layout>
                            <Dashboard />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/drugs" element={
                    <PrivateRoute>
                        <Layout>
                            <Drugs />
                        </Layout>
                    </PrivateRoute>
                } />

                {/* --- مسیرهای جدید برای بخش بیماران --- */}
                <Route path="/patients" element={
                    <PrivateRoute>
                        <Layout>
                            <Patients /> {/* صفحه لیست بیماران */}
                        </Layout>
                    </PrivateRoute>
                } />

                 <Route path="/patients/new" element={
                    <PrivateRoute>
                        <Layout>
                            <PatientForm /> {/* صفحه ساخت بیمار جدید */}
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/patients/:id" element={
                    <PrivateRoute>
                        <Layout>
                            <PatientDetail /> {/* صفحه مشاهده جزئیات بیمار */}
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/patients/edit/:id" element={
                    <PrivateRoute>
                        <Layout>
                            <PatientForm />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/warehouses" element={
                    <PrivateRoute>
                        <Layout>
                            <Warehouses />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/inventory-items" element={
                    <PrivateRoute>
                        <Layout>
                            <InventoryItems />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/inventory-transactions" element={
                    <PrivateRoute>
                        <Layout>
                            <InventoryTransactions />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/inventory-transactions/:id" element={
                    <PrivateRoute>
                        <Layout>
                            <InventoryTransactionDetail />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/inventory-add-stock" element={
                    <PrivateRoute>
                        <Layout>
                            <AddStock />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/prescriptions" element={
                    <PrivateRoute>
                        <Layout>
                            <Prescriptions />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/prescriptions/new" element={
                    <PrivateRoute>
                        <Layout>
                            <CreatePrescription />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/finance/summary" element={
                    <PrivateRoute>
                        <Layout>
                            <FinanceSummary />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="/finance/monthly-income" element={
                    <PrivateRoute>
                        <Layout>
                            <MonthlyIncome />
                        </Layout>
                    </PrivateRoute>
                } />

                <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
        </Router>
    );
}

export default App;
