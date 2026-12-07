import cv2
import numpy as np
#import matplotlib.pyplot as plt

def main():
    # Load images
    images = []
    images.append(cv2.imread('bandStand1.jpg'))
    images.append(cv2.imread('bandStand2.jpg'))
    images.append(cv2.imread('bandStand3.jpg'))
    # Add more images as needed

    # Convert images to grayscale
    gray_images = [cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) for img in images]

    # Initialize SIFT detector
    sift = cv2.SIFT_create()

    # Find keypoints and descriptors for all images
    keypoints_list, descriptors_list = [], []
    for img_gray in gray_images:
        keypoints, descriptors = sift.detectAndCompute(img_gray, None)
        keypoints_list.append(keypoints)
        descriptors_list.append(descriptors)

    # Initialize FLANN matcher
    FLANN_INDEX_KDTREE = 1
    index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
    search_params = dict(checks=50)
    flann = cv2.FlannBasedMatcher(index_params, search_params)

    # Match descriptors between consecutive pairs of images
    good_matches_list = []
    for i in range(len(images)-1):
        matches = flann.knnMatch(descriptors_list[i], descriptors_list[i+1], k=2)

        # Apply ratio test to find good matches
        good_matches = []
        for m, n in matches:
            if m.distance < 0.7 * n.distance:
                good_matches.append(m)

        good_matches_list.append(good_matches)

    # Create panorama
    stitched_image = images[0]

    for i in range(len(images)-1):
        # Find homography between consecutive images
        src_points = np.float32([keypoints_list[i][m.queryIdx].pt for m in good_matches_list[i]]).reshape(-1, 1, 2)
        dst_points = np.float32([keypoints_list[i+1][m.trainIdx].pt for m in good_matches_list[i]]).reshape(-1, 1, 2)

        homography, _ = cv2.findHomography(src_points, dst_points, cv2.RANSAC, 5.0)

        # Warp images
        height, width = gray_images[i+1].shape
        stitched_image = cv2.warpPerspective(stitched_image, homography, (width*2, height))

        # Combine images
        stitched_image[0:height, 0:width] = images[i+1]

    # Display the stitched image
    #plt.imshow(stitched_image)
    #plt.show()
    cv2.imshow('Stitched Image', stitched_image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
