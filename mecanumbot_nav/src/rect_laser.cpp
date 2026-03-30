#include <memory>
#include <cmath>
#include <limits>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/laser_scan.hpp"

using std::placeholders::_1;

class RectificatedLaserNode : public rclcpp::Node
{
public:
  RectificatedLaserNode()
  : Node("rectificated_laser"),
    laser_incline_(0.261799),   // ~15°
    laser_height_(0.4)
  {
    publisher_ = this->create_publisher<sensor_msgs::msg::LaserScan>(
      "/rectificated_scan", 20);

    subscription_ = this->create_subscription<sensor_msgs::msg::LaserScan>(
      "/scan", 20, std::bind(&RectificatedLaserNode::scanCallback, this, _1));
  }

private:
  void scanCallback(const sensor_msgs::msg::LaserScan::SharedPtr scan)
  {
    auto msg = sensor_msgs::msg::LaserScan();
    msg.header = scan->header;
    msg.header.frame_id = "rectificated_laser";
    msg.angle_min = scan->angle_min;
    msg.angle_max = scan->angle_max;
    msg.angle_increment = scan->angle_increment;
    msg.time_increment = scan->time_increment;
    msg.range_min = scan->range_min;
    msg.range_max = scan->range_max;
    msg.ranges.resize(scan->ranges.size());
    msg.intensities.resize(scan->intensities.size());

    auto per_sample_max = calculateSamples(
      static_cast<int>(scan->ranges.size()),
      scan->angle_min,
      scan->angle_max,
      laser_height_ / std::tan(laser_incline_),
      132
    );

    for (size_t i = 0; i < scan->ranges.size(); ++i) {
      double r = scan->ranges[i] * std::cos(laser_incline_);
      double max_allowed = per_sample_max[i];

      if (r > max_allowed) {
        r = std::numeric_limits<double>::infinity();
      }

      msg.ranges[i] = r;
      msg.intensities[i] = scan->intensities[i];
    }

    publisher_->publish(msg);
  }

  std::vector<double> calculateSamples(
      int n_samples,
      double min_angle,
      double max_angle,
      double min_range,
      int edge_sample)
  {
    std::vector<double> ranges(n_samples, std::numeric_limits<double>::infinity());
    int mean_sample = n_samples / 2;
    double angle_per_sample = (max_angle - min_angle) / n_samples;

    for (int element = edge_sample; element < n_samples - edge_sample + 1; ++element) {
      int curr_sample = std::abs(element - mean_sample);
      double curr_angle = angle_per_sample * curr_sample;
      ranges[element] = min_range / std::cos(curr_angle);
    }

    return ranges;
  }

  double laser_incline_;
  double laser_height_;

  rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr subscription_;
  rclcpp::Publisher<sensor_msgs::msg::LaserScan>::SharedPtr publisher_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<RectificatedLaserNode>());
  rclcpp::shutdown();
  return 0;
}
