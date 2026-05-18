// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title ForensicAnchor
 * @notice Anchors FORENSEEK report hashes on Polygon Amoy testnet
 */
contract ForensicAnchor {
    struct Anchor {
        bytes32 reportHash;
        string jobId;
        address anchoredBy;
        uint256 timestamp;
    }

    uint256 public anchorCount;
    mapping(uint256 => Anchor) public anchors;

    event ReportAnchored(
        uint256 indexed anchorId,
        address indexed anchoredBy,
        bytes32 reportHash,
        string jobId
    );

    function anchorReport(bytes32 reportHash, string calldata jobId) external returns (uint256) {
        anchorCount++;
        anchors[anchorCount] = Anchor({
            reportHash: reportHash,
            jobId: jobId,
            anchoredBy: msg.sender,
            timestamp: block.timestamp
        });
        emit ReportAnchored(anchorCount, msg.sender, reportHash, jobId);
        return anchorCount;
    }

    function getAnchor(uint256 anchorId)
        external
        view
        returns (bytes32 reportHash, string memory jobId, address anchoredBy, uint256 timestamp)
    {
        Anchor memory a = anchors[anchorId];
        return (a.reportHash, a.jobId, a.anchoredBy, a.timestamp);
    }
}
