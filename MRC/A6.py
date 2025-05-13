import numpy as np
import numpy.linalg as linalg
import matplotlib.pyplot as plt
import matplotlib.cm as cm

from IPython.display import display
from IPython.core.pylabtools import figsize, getfigs
import scipy.spatial

import IPython
import cProfile
import pstats
from joblib import Parallel, delayed
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors

def rate_placements(point_cloud):
    """
    This function returns the angles of each point in point_cloud
    with respect to the Z-axis
    """
    # YOUR CODE HERE
    # The Z-axis in the world frame is [0, 0, 1]
    z_axis = np.array([0, 0, 1])
    kdtree = scipy.spatial.cKDTree(point_cloud)
    neighbors_results = kdtree.query_ball_point(x=point_cloud, r=0.04, p=2)
    angles = []
    
    for i, point_neighbors_idx in enumerate(neighbors_results):
        # Exclude the point itself and ensure there are enough neighbors
        neighbors_idx_array = np.array(point_neighbors_idx)
        neighbors_idx = neighbors_idx_array[neighbors_idx_array != i]
        
        if len(neighbors_idx) < 3:
            # If there aren't enough neighbors, mark the point as having no usable neighborhood
            angles.append(np.nan)
            continue
        
        # Get the neighborhood points
        neighbors = point_cloud[neighbors_idx]
        
        # Calculate the normal vector for the neighborhood
        centroid = np.mean(neighbors, axis=0)
        cov_matrix = np.zeros((3,3))
        for neighbor in neighbors:
            cov_matrix += np.outer(neighbor - centroid, neighbor - centroid)

        # Compute eigenvalues and eigenvectors
        eigenvalues, eigenvectors = linalg.eig(cov_matrix)
        # The normal vector corresponds to the eigenvector with the smallest eigenvalue
        normal_vector = eigenvectors[:, np.argmin(eigenvalues)]
        
        # Calculate the angle between the normal vector and the Z-axis
    
        # Compute the cosine of the angle between the normal vector and Z-axis
        cos_theta = np.dot(normal_vector, z_axis) / np.linalg.norm(normal_vector)
    
        # Ensure the value is within the valid range for arccos
        cos_theta = np.clip(cos_theta, -1.0, 1.0)
    
        # Compute the angle in degrees
        angles.append(np.arccos(cos_theta))
    
    return np.array(angles)


def rate_placements_optimized(point_cloud):
    """
    This function returns the angles of each point in point_cloud
    with respect to the Z-axis
    """
    num_points = point_cloud.shape[0]
    angles = np.full(num_points, np.nan)
    z_axis = np.array([0, 0, 1])

    nbrs = NearestNeighbors(radius=4.0, algorithm='kd_tree')
    nbrs.fit(point_cloud)

    for i in range(0, num_points, 10000):
        batch_indices = np.arange(i, min(i + 10000, num_points))
        batch_points = point_cloud[batch_indices]

        neighborhoods_indices = nbrs.radius_neighbors(batch_points, return_distance=False)

        for j, neighbors_indices in enumerate(neighborhoods_indices):
            current_point_index = batch_indices[j]
            valid_neighbors_indices = neighbors_indices[neighbors_indices != current_point_index]

            if len(valid_neighbors_indices) >= 3:
                neighbors = point_cloud[valid_neighbors_indices]
                centroid = np.mean(neighbors, axis=0)
                centered_neighbors = neighbors - centroid
                cov_matrix = np.cov(centered_neighbors.T)
                eigenvalues, eigenvectors = linalg.eig(cov_matrix)
                normal_vector = eigenvectors[:, np.argmin(eigenvalues)]
                normal_vector = normal_vector / np.linalg.norm(normal_vector)
                cos_theta = np.dot(normal_vector, z_axis)
                cos_theta = np.clip(cos_theta, -1.0, 1.0)
                angles[current_point_index] = np.arccos(cos_theta)

    return angles

def calculate_angles_pca_optimized(point_cloud, radius=4.0, min_neighbors=3, batch_size=5000):
    num_points = point_cloud.shape[0]
    angles = np.full(num_points, np.nan)
    z_axis = np.array([0, 0, 1])

    nbrs = NearestNeighbors(radius=radius, algorithm='kd_tree')
    nbrs.fit(point_cloud)

    for i in range(0, num_points, batch_size):
        batch_indices = np.arange(i, min(i + batch_size, num_points))
        batch_points = point_cloud[batch_indices]

        neighborhoods_indices = nbrs.radius_neighbors(batch_points, return_distance=False)

        for j, neighbors_indices in enumerate(neighborhoods_indices):
            current_point_index = batch_indices[j]
            valid_neighbors_indices = neighbors_indices[neighbors_indices != current_point_index]

            if len(valid_neighbors_indices) >= min_neighbors:
                neighbors = point_cloud[valid_neighbors_indices]
                pca = PCA(n_components=3)
                pca.fit(neighbors)
                normal_vector = pca.components_[np.argmin(pca.explained_variance_)]
                normal_vector = normal_vector / np.linalg.norm(normal_vector)
                cos_theta = np.dot(normal_vector, z_axis)
                cos_theta = np.clip(cos_theta, -1.0, 1.0)
                angles[current_point_index] = np.arccos(cos_theta)

    return angles

def estimate_normal(neighbors):
    if neighbors.shape[0] < 3:
        return None
    pca = PCA(n_components=3)
    pca.fit(neighbors)
    eigenvalues = pca.explained_variance_
    eigenvectors = pca.components_
    # The normal is the eigenvector corresponding to the smallest eigenvalue
    normal_vector = eigenvectors[np.argmin(eigenvalues)]
    return normal_vector

def process_point_pca(point_index, point_cloud, nbrs, radius):
    point = point_cloud[point_index]
    neighbors_indices = nbrs.radius_neighbors(point.reshape(1, -1), return_distance=False)[0]
    valid_neighbors_indices = neighbors_indices[neighbors_indices != point_index]

    if len(valid_neighbors_indices) >= 3:
        neighbors = point_cloud[valid_neighbors_indices]
        normal = estimate_normal(neighbors)
        if normal is not None:
            z_axis = np.array([0, 0, 1])
            cos_theta = np.dot(normal, z_axis) / np.linalg.norm(normal)
            return np.arccos(np.clip(cos_theta, -1.0, 1.0))
    return np.nan

def calculate_angles_parallel_pca(point_cloud, radius=4.0, n_jobs=-1):
    num_points = point_cloud.shape[0]
    angles = np.full(num_points, np.nan)
    nbrs = NearestNeighbors(radius=radius, algorithm='kd_tree').fit(point_cloud)

    results = Parallel(n_jobs=n_jobs)(delayed(process_point_pca)(i, point_cloud, nbrs, radius) for i in range(num_points))
    angles[:] = results
    return angles

#point_cloud = np.loadtxt("/Users/amrit/Documents/Projects/MRC/cloud.asc")
#angles = calculate_angles_parallel_pca(point_cloud)
# def run_profiler():
#     angles = calculate_angles_parallel_pca(point_cloud)

# cProfile.run('run_profiler()', 'profile_output')

# p = pstats.Stats('profile_output')
# p.sort_stats('tottime').print_stats(20)

def assign_colors_by_angle(angles):
    """
    Assigns colors (RGB [0-255]) to each angle based on a green-to-red colormap.
    """
    num_angles = len(angles)
    colors_rgb_255 = np.zeros((num_angles, 3), dtype=np.uint8)
    cmap = cm.get_cmap('RdYlGn').reversed()

    for i, angle in enumerate(angles):
        if np.isnan(angle):
            colors_rgb_255[i, :] = [128, 128, 128] # Gray for NaN angles
        else:
            normalized_angle = angle / (np.pi / 2)
            normalized_angle = np.clip(normalized_angle, 0, 1)
            color_rgba = cmap(normalized_angle)
            colors_rgb_255[i, :3] = (np.array(color_rgba[:3]) * 255).astype(np.uint8)

    return colors_rgb_255

def save_as_ply(filename, points):
    assert points.ndim == 2
    assert points.shape[1] == 6
    header = """ply
format ascii 1.0
element vertex {0}
property float x
property float y
property float z
property uchar red
property uchar green
property uchar blue
element face 0
property list uchar int vertex_indices
end_header\n"""
    number_of_points = points.shape[0]
    with open(filename, "w") as ply_file:
        ply_file.write(header.format(number_of_points))
        point_format = ("%.18f", "%.18f", "%.18f", "%d", "%d", "%d")
        np.savetxt(ply_file, points, delimiter=" ", fmt=point_format)

# Load your point cloud
point_cloud_xyz = np.loadtxt("/Users/amrit/Documents/Projects/MRC/cloud.asc")

# Map the angles to a color space here
angles = rate_placements(point_cloud_xyz)
colors_255 = assign_colors_by_angle(angles)

# Construct array with x,y,z,r,g,b as columns
point_cloud_rgb = np.hstack((point_cloud_xyz[:, :3], colors_255))

# Use the following line to save your point cloud as a ply file
save_as_ply("result.ply", point_cloud_rgb)

# Visualization
fig = plt.figure()
ax = fig.add_subplot(projection='3d')
plot_colors = colors_255 / 255.0
ax.scatter(point_cloud_rgb[:,0], point_cloud_rgb[:,1], -point_cloud_rgb[:,2], c=plot_colors, s=0.01)
ax.set_xlabel('X')
ax.set_ylabel('Y')
ax.set_zlabel('-Z') # Invert Z for typical orientation
plt.title('Colored Point Cloud')
plt.show()