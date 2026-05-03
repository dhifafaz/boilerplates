import { createBrowserRouter, RouterProvider } from 'react-router-dom';
import authRoutes from './auth.routes';
import mainRoutes from './main.routes';
import adminRoutes from './admin.routes';
import { Suspense } from 'react';

const router = createBrowserRouter([
  ...authRoutes,
  ...mainRoutes,
  ...adminRoutes,
]);

const RouteIndex = () => {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <RouterProvider router={router} />
    </Suspense>
  );
};

export default RouteIndex;
