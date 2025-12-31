/**
 * Creating an sidebar entry.
 * @returns {import('@docusaurus/plugin-content-docs').SidebarsConfig}
 */
module.exports = {
  tutorialSidebar: [
    'intro',
    'chatbot',
    {
      type: 'category',
      label: 'PART I – Foundations of Physical AI',
      items: [
        'part-i-foundations/what-is-physical-ai',
        'part-i-foundations/basics-of-robotics-systems',
        'part-i-foundations/ai-meets-physical-world',
        'part-i-foundations/software-stack-humanoid-robots',
        'part-i-foundations/simulation-before-reality'
      ],
    },
    {
      type: 'category',
      label: 'PART II – The Robotic Nervous System (ROS 2)',
      items: [
        'part-ii-ros/introduction-to-ros2',
        'part-ii-ros/nodes-topics-messages',
        'part-ii-ros/services-actions-parameters',
        'part-ii-ros/writing-ros2-nodes-python',
        'part-ii-ros/urdf-robot-description'
      ],
    },
    {
      type: 'category',
      label: 'PART III – Digital Twins & Robot Brains',
      items: [
        'part-iii-digital-twins/gazebo-physics-simulation',
        'part-iii-digital-twins/sensors-in-simulation',
        'part-iii-digital-twins/unity-human-robot-interaction',
        'part-iii-digital-twins/nvidia-isaac-sim',
        'part-iii-digital-twins/isaac-ros-navigation'
      ],
    },
    {
      type: 'category',
      label: 'PART IV – Vision-Language-Action & Autonomy',
      items: [
        'part-iv-vision-language-action/what-is-vision-language-action',
        'part-iv-vision-language-action/voice-to-text-whisper',
        'part-iv-vision-language-action/language-to-action-planning',
        'part-iv-vision-language-action/autonomous-decision-making',
        'part-iv-vision-language-action/capstone-autonomous-humanoid'
      ],
    },
  ],
};