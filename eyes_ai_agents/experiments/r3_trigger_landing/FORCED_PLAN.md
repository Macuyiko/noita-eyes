# Trigger positions shared by every surviving relaxed opening schedule

Use the existing landing-slot segment graph for each of the two
opening pairs and each globally surviving width/stride/landing triple.
For a fixed triple, intersect the trigger positions over all paths
to the end of the opening. Also intersect over landing slots at each
stride. This gives forced trigger placements under the paired-shape
premise independently of the rest of the trigger permutation.
Verify the set by removing candidate trigger vertices from the DAG and
rerunning path reachability. Every position must use the established raw
coordinates. No additional text premise or target key search.
